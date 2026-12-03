# Cycle de simulation (toutes les 10 minutes)

Simulation uniquement : 50 $ fictifs, aucun ordre réel, aucune connexion de compte, aucun identifiant demandé.

1. `python3 trader.py status` : si `halted` est vrai, ne rien faire d'autre. Sinon, revoir chaque pari ouvert et le clore avec `trader.py close ID "raison"` si :
   - l'écart entre ma probabilité et le prix bid/ask est retombé sous 3 points ;
   - ma probabilité a bougé de plus de 5 points depuis l'entrée ;
   - ou le marché se termine dans l'heure (`ends_within_1h`).
2. `python3 trader.py scan` : récupère jusqu'à 1 000 marchés et écarte ceux qui finissent dans moins de 2 h, qui ont moins de 5 000 $ de liquidité ou dont la source officielle n'est pas identifiable (« consensus of credible reporting » = pas de source).
3. Pour les candidats analysables (prix entre 5 et 95 %), lire les règles en entier (`rules` dans candidates.json) et la source.
4. Sentiment : X est inaccessible sans compte API, donc à la place, WebSearch (actualité fraîche, sources crédibles, en ignorant la promo et les bots).
5. Probabilité propre : à partir des données vérifiables (CoinGecko pour la crypto, volatilité réalisée sur 30 jours, modèle de franchissement de seuil corrigé des queues épaisses), des règles et de l'actualité.
6. Ne garder que les écarts > 8 points face au prix exécutable (ask pour acheter).
7. `python3 trader.py open ...` vérifie le carnet (revente complète ≤ 3 % de perte), applique Kelly/2 plafonné à 6 %, limite à 5 paris et écrit dans paris.txt AVANT l'entrée.
8. Drawdown ≥ 40 % depuis le plus haut : `status` arrête tout. Écrire un bilan dans paris.txt et prévenir l'utilisateur.
9. Commit et push de sim/ uniquement quand un pari est ouvert ou fermé, ou en cas d'arrêt.
