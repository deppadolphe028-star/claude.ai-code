"""Logo d'A R Rénovation : monogramme AR reconstruit en vectoriel.

Les mesures viennent de la planche du logo choisi (version principale, monogramme de 316 px) :
la jambe gauche du A s'appuie sur la hampe du R, les traits ont tous la même épaisseur, la barre
du A est couleur sable. Ce script écrit, dans ce dossier et à la racine du site :
  logo/monogramme.svg   monogramme seul (lin et sable), fond transparent
  favicon.svg           icône de l'onglet : monogramme sur carré anthracite arrondi
et affiche les tracés à copier dans les pages (en-tête et pied de page).

Usage : python3 logo/generer.py
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LIN, SABLE, BRONZE, ANTHRACITE = '#f3eee6', '#d7a46c', '#8f5b36', '#15181b'

# Mesures sur la planche, en pixels (origine : coin haut gauche du monogramme)
X0, Y0 = 541.5, 321.5
TOP, BOTTOM = 321.5, 637.5
STEM_L, STEM_R = 689.6, 739.0                    # hampe du R
SLOPE_A = 0.46875                                # jambe du A : x recule de 0,469 px par px de hauteur
outer_a = lambda y: 680.0 - SLOPE_A * (y - 342)
inner_a = lambda y: 685.6 - SLOPE_A * (y - 446)
SLOPE_R = 0.2359                                 # jambe du R
leg_r_right = lambda y: 823.7 + SLOPE_R * (y - 494)
leg_r_left = lambda y: 769.5 + SLOPE_R * (y - 494)
RIGHT = 857.5                                    # flanc droit de la panse
TOP_R, TOP_CY = 68.3, TOP + 68.3                 # arrondi haut de la panse
LOW_R, LOW_CY = 69.0, 420.2                      # arrondi bas de la panse
NOTCH = 489.4                                    # haut de l'encoche entre hampe et jambe
COUNTER = (STEM_R, 370.8, 808.2, 440.0, 21.0)    # contre-poinçon : x0, y0, x1, y1, rayon
BAR = (528.8, 573.4)                             # barre du A


def f(v):
    s = f'{v:.1f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def pt(x, y):
    return f'{f(x - X0)} {f(y - Y0)}'


def junction():
    """Point où l'arrondi bas de la panse rejoint le bord droit de la jambe du R."""
    cx = RIGHT - LOW_R
    lo, hi = LOW_CY, LOW_CY + LOW_R
    g = lambda y: cx + math.sqrt(max(0.0, LOW_R ** 2 - (y - LOW_CY) ** 2)) - leg_r_right(y)
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
    return leg_r_right(lo), lo


def paths():
    y_meet = 446 - (STEM_L - 685.6) / SLOPE_A            # le bord intérieur du A rejoint la hampe
    leg_a = (f'M{pt(outer_a(BOTTOM), BOTTOM)}L{pt(STEM_L, TOP)}L{pt(STEM_L, y_meet)}'
             f'L{pt(inner_a(BOTTOM), BOTTOM)}Z')
    jx, jy = junction()
    r_outer = (f'M{pt(STEM_L, TOP)}H{f(RIGHT - TOP_R - X0)}'
               f'A{f(TOP_R)} {f(TOP_R)} 0 0 1 {pt(RIGHT, TOP_CY)}'
               f'V{f(LOW_CY - Y0)}'
               f'A{f(LOW_R)} {f(LOW_R)} 0 0 1 {pt(jx, jy)}'
               f'L{pt(leg_r_right(BOTTOM), BOTTOM)}H{f(leg_r_left(BOTTOM) - X0)}'
               f'L{pt(leg_r_left(NOTCH), NOTCH)}H{f(STEM_R - X0)}V{f(BOTTOM - Y0)}H{f(STEM_L - X0)}Z')
    x0, y0, x1, y1, r = COUNTER
    counter = (f'M{pt(x0, y0)}H{f(x1 - r - X0)}A{f(r)} {f(r)} 0 0 1 {pt(x1, y0 + r)}'
               f'V{f(y1 - r - Y0)}A{f(r)} {f(r)} 0 0 1 {pt(x1 - r, y1)}H{f(x0 - X0)}Z')
    # La barre passe un peu sous la jambe et sous la hampe : aucun liseré entre les couleurs
    b0, b1 = BAR
    bar = (f'M{pt(inner_a(b0) - 3, b0)}H{f(STEM_L + 3 - X0)}V{f(b1 - Y0)}'
           f'H{f(inner_a(b1) - 3 - X0)}Z')
    return leg_a + r_outer + counter, bar


SIZE = round(BOTTOM - TOP)                     # 316 : le monogramme est carré


def monogram_svg(letters, bar, fill_letters, fill_bar, extra=''):
    return (f'<path fill="{fill_bar}" d="{bar}"/>'
            f'<path fill="{fill_letters}" fill-rule="evenodd" d="{letters}"/>{extra}')


if __name__ == '__main__':
    letters, bar = paths()
    (ROOT / 'logo' / 'monogramme.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}">'
        f'<title>A R Rénovation</title>{monogram_svg(letters, bar, LIN, SABLE)}</svg>\n', encoding='utf-8')
    # Icône : carré anthracite arrondi, monogramme à 64 % de la largeur, légèrement remonté
    k = 0.64 * 512 / SIZE
    off = (512 - SIZE * k) / 2
    icon = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
            f'<rect width="512" height="512" rx="112" fill="{ANTHRACITE}"/>'
            f'<g transform="translate({f(off)} {f(off - 6)}) scale({k:.4f})">{monogram_svg(letters, bar, LIN, SABLE)}</g></svg>\n')
    (ROOT / 'favicon.svg').write_text(icon, encoding='utf-8')
    print('lettres :', letters)
    print('barre   :', bar)
