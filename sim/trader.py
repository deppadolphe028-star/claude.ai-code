#!/usr/bin/env python3
"""Simulateur de trading fictif sur Polymarket (lecture seule, aucune connexion de compte).

Sous-commandes :
  scan                      -> récupère jusqu'à 1000 marchés, applique les filtres, écrit candidates.json
  book TOKEN STAKE          -> simule l'achat de STAKE $ puis la revente immédiate ; affiche la perte de sortie
  size P PRICE              -> mise Kelly/2 plafonnée à 6 % de la cagnotte
  open  ...                 -> ouvre un pari fictif (journalisé dans paris.txt AVANT l'entrée)
  close ID REASON           -> revend un pari au prix bid du carnet
  status                    -> valorise les positions, met à jour le plus haut, vérifie le drawdown
"""
import argparse, json, sys, os, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state.json")
LOG = os.path.join(HERE, "paris.txt")
GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"
START_BANKROLL = 50.0
MAX_OPEN, CAP, MAX_EXIT_LOSS, MIN_EDGE, MAX_DD = 5, 0.06, 0.03, 0.08, 0.40


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "paper-sim/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def now():
    return datetime.now(timezone.utc)


def parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"cash": START_BANKROLL, "peak": START_BANKROLL, "open": [], "closed": [], "next_id": 1, "halted": False}


def save_state(s):
    json.dump(s, open(STATE, "w"), indent=2, ensure_ascii=False)


def log(text):
    with open(LOG, "a") as f:
        f.write(text.rstrip() + "\n\n")


# ---------- 1-2. Récupération et filtres ----------
WEAK_SOURCES = ("consensus of credible reporting", "credible reporting", "consensus of credible")


def official_source(m):
    src = (m.get("resolutionSource") or "").strip()
    desc = m.get("description") or ""
    if src:
        return src
    low = desc.lower()
    i = low.find("resolution source")
    if i == -1:
        return None
    snippet = desc[i:i + 300].split("\n")[0]
    if any(w in snippet.lower() for w in WEAK_SOURCES):
        return None  # pas de source officielle unique
    return snippet


def cmd_scan(_):
    markets, offset = [], 0
    while len(markets) < 1000:
        q = urllib.parse.urlencode({"active": "true", "closed": "false", "limit": 100, "offset": offset,
                                    "order": "liquidityNum", "ascending": "false"})
        page = get(f"{GAMMA}/markets?{q}")
        if not page:
            break
        markets += page
        offset += len(page)
        if len(page) < 100:
            break
    markets = markets[:1000]
    cutoff = now() + timedelta(hours=2)
    stats = {"fetched": len(markets), "too_soon": 0, "low_liq": 0, "no_source": 0, "no_book": 0}
    out = []
    for m in markets:
        end = parse_dt(m.get("endDate"))
        if not end or end < cutoff:
            stats["too_soon"] += 1; continue
        if float(m.get("liquidityNum") or 0) < 5000:
            stats["low_liq"] += 1; continue
        if not m.get("enableOrderBook") or not m.get("acceptingOrders"):
            stats["no_book"] += 1; continue
        src = official_source(m)
        if not src:
            stats["no_source"] += 1; continue
        out.append({
            "id": m["id"], "slug": m.get("slug"), "question": m["question"], "end": m["endDate"],
            "liquidity": round(float(m["liquidityNum"])), "outcomes": json.loads(m["outcomes"]),
            "prices": [float(x) for x in json.loads(m["outcomePrices"])],
            "tokens": json.loads(m["clobTokenIds"]), "source": src, "rules": m.get("description", ""),
        })
    json.dump(out, open(os.path.join(HERE, "candidates.json"), "w"), indent=1, ensure_ascii=False)
    stats["kept"] = len(out)
    print(json.dumps(stats))


# ---------- 6. Carnet d'ordres ----------
def book(token):
    b = get(f"{CLOB}/book?token_id={token}")
    asks = sorted(((float(x["price"]), float(x["size"])) for x in b.get("asks", [])))
    bids = sorted(((float(x["price"]), float(x["size"])) for x in b.get("bids", [])), reverse=True)
    return asks, bids


def fill_buy(asks, dollars):
    shares, left = 0.0, dollars
    for p, sz in asks:
        take = min(sz, left / p)
        shares += take; left -= take * p
        if left <= 1e-9:
            return shares
    return None  # pas assez de profondeur


def fill_sell(bids, shares):
    proceeds, left = 0.0, shares
    for p, sz in bids:
        take = min(sz, left)
        proceeds += take * p; left -= take
        if left <= 1e-9:
            return proceeds
    return None


def exit_check(token, stake):
    asks, bids = book(token)
    sh = fill_buy(asks, stake)
    if sh is None:
        return {"ok": False, "why": "profondeur ask insuffisante"}
    back = fill_sell(bids, sh)
    if back is None:
        return {"ok": False, "why": "profondeur bid insuffisante"}
    loss = 1 - back / stake
    return {"ok": loss <= MAX_EXIT_LOSS, "shares": sh, "avg_price": stake / sh,
            "liquidation": back, "exit_loss": round(loss, 4),
            "best_ask": asks[0][0] if asks else None, "best_bid": bids[0][0] if bids else None}


def cmd_book(a):
    print(json.dumps(exit_check(a.token, a.stake)))


# ---------- 7. Kelly ----------
def bankroll_value(s):
    return s["cash"] + sum(p.get("mark", p["stake"]) for p in s["open"])


def kelly_stake(p, price, bankroll):
    if p <= price:
        return 0.0
    f = (p - price) / (1 - price)
    return round(min(f / 2, CAP) * bankroll, 2)


def cmd_size(a):
    s = load_state()
    bk = bankroll_value(s)
    print(json.dumps({"bankroll": round(bk, 2), "stake": kelly_stake(a.p, a.price, bk)}))


# ---------- 8. Entrée ----------
def cmd_open(a):
    s = load_state()
    if s["halted"]:
        sys.exit("Expérience arrêtée.")
    if len(s["open"]) >= MAX_OPEN:
        sys.exit("Déjà 5 paris ouverts.")
    if abs(a.p - a.price) <= MIN_EDGE:
        sys.exit("Écart <= 8 points.")
    stake = kelly_stake(a.p, a.price, bankroll_value(s))
    stake = min(stake, s["cash"])
    if stake < 1:
        sys.exit(f"Mise trop faible ({stake}).")
    chk = exit_check(a.token, stake)
    if not chk["ok"]:
        sys.exit(f"Carnet refusé : {chk}")
    pid = s["next_id"]
    log(f"""[{now():%Y-%m-%d %H:%M} UTC] ENTRÉE #{pid}
Marché : {a.question} ({a.slug}) — issue achetée : {a.outcome}
Ma probabilité : {a.p:.0%} | Prix : {a.price:.3f} (prix moyen exécuté {chk['avg_price']:.3f})
Mise fictive : {stake:.2f} $ ({chk['shares']:.2f} parts) | Perte de sortie immédiate : {chk['exit_loss']:.1%}
Condition de sortie : écart < 3 pts, ou ma proba bouge de > 5 pts, ou fin du marché dans l'heure. {a.exit}
Raison : {a.reason}""")
    s["cash"] -= stake
    s["open"].append({"id": pid, "market_id": a.market_id, "slug": a.slug, "question": a.question,
                      "outcome": a.outcome, "token": a.token, "p": a.p, "entry_price": chk["avg_price"],
                      "shares": chk["shares"], "stake": stake, "mark": chk["liquidation"],
                      "end": a.end, "opened": now().isoformat()})
    s["next_id"] += 1
    save_state(s)
    print(json.dumps({"opened": pid, "stake": stake}))


def cmd_close(a):
    s = load_state()
    pos = next((p for p in s["open"] if p["id"] == a.id), None)
    if not pos:
        sys.exit("Pari introuvable.")
    _, bids = book(pos["token"])
    proceeds = fill_sell(bids, pos["shares"]) or sum(p * min(sz, pos["shares"]) for p, sz in bids[:1])
    pnl = proceeds - pos["stake"]
    s["cash"] += proceeds
    s["open"].remove(pos)
    pos.update(closed=now().isoformat(), proceeds=proceeds, pnl=pnl, reason=a.reason)
    s["closed"].append(pos)
    save_state(s)
    log(f"[{now():%Y-%m-%d %H:%M} UTC] SORTIE #{pos['id']} — {pos['question']}\n"
        f"Revente : {proceeds:.2f} $ (mise {pos['stake']:.2f} $) → P&L {pnl:+.2f} $\nRaison : {a.reason}")
    print(json.dumps({"closed": pos["id"], "pnl": round(pnl, 2), "cash": round(s["cash"], 2)}))


# ---------- 9 + drawdown ----------
def cmd_status(_):
    s = load_state()
    rows = []
    for p in s["open"]:
        try:
            asks, bids = book(p["token"])
            p["mark"] = fill_sell(bids, p["shares"]) or 0.0
            p["bid"] = bids[0][0] if bids else 0
            p["ask"] = asks[0][0] if asks else 1
        except Exception as e:
            p["err"] = str(e)
        end = parse_dt(p["end"])
        p["ends_within_1h"] = bool(end and end - now() < timedelta(hours=1))
        rows.append({k: p.get(k) for k in ("id", "question", "outcome", "p", "entry_price", "bid", "ask",
                                           "stake", "mark", "ends_within_1h")})
    total = bankroll_value(s)
    s["peak"] = max(s["peak"], total)
    dd = 1 - total / s["peak"]
    if (dd >= MAX_DD or total <= 0) and not s["halted"]:
        s["halted"] = True
        log(f"[{now():%Y-%m-%d %H:%M} UTC] ARRÊT — valeur {total:.2f} $, plus haut {s['peak']:.2f} $, "
            f"drawdown {dd:.1%}. Bilan à rédiger ci-dessous.")
    save_state(s)
    print(json.dumps({"cash": round(s["cash"], 2), "total": round(total, 2), "peak": round(s["peak"], 2),
                      "drawdown": round(dd, 4), "halted": s["halted"], "open": rows}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan").set_defaults(f=cmd_scan)
    b = sub.add_parser("book"); b.add_argument("token"); b.add_argument("stake", type=float); b.set_defaults(f=cmd_book)
    z = sub.add_parser("size"); z.add_argument("p", type=float); z.add_argument("price", type=float); z.set_defaults(f=cmd_size)
    o = sub.add_parser("open")
    for k in ("market_id", "slug", "question", "outcome", "token", "end", "exit", "reason"):
        o.add_argument("--" + k, required=True)
    o.add_argument("--p", type=float, required=True); o.add_argument("--price", type=float, required=True)
    o.set_defaults(f=cmd_open)
    c = sub.add_parser("close"); c.add_argument("id", type=int); c.add_argument("reason"); c.set_defaults(f=cmd_close)
    sub.add_parser("status").set_defaults(f=cmd_status)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
