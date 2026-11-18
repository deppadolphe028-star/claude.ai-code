"""Fabrique le fichier à mettre en ligne : ar-renovation-site.zip, à la racine du dépôt.

Le zip ne contient que ce que le site affiche : les pages, le style, les scripts, les polices
(avec leurs licences), les textures de la 3D, les icônes et les photos utilisées par les pages.
Les outils (generer.py…), le README et les photos non affichées restent en dehors.
Les fichiers sont à la racine du zip : il se dépose tel quel sur Cloudflare Pages
(Workers & Pages > Create application > Get started > Drag and drop your files).

Usage : python3 outils/archive.py
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ['index.html', 'mentions-legales.html', '404.html']
FILES = ['styles.css', 'script.js', 'roof3d.js', 'three.min.js',
         'favicon.svg', 'favicon-32.png', 'apple-touch-icon.png', 'og-image.jpg', 'logo/icone-512.png']
FOLDERS = [('fonts', ('*.woff2', 'OFL-*.txt')), ('textures', ('*.webp',))]


def referenced(name):
    """Fichiers du site cités par une page ou par la feuille de style
    (images, liens, icônes, scripts, données structurées, url(...) du CSS)."""
    text = (ROOT / name).read_text(encoding='utf-8')
    found = set()
    pattern = r'(?:src|href)="([^"#?]+)"|"(?:image|logo)": "([^"]+)"|url\(([^)"\']+)\)'
    for groups in re.findall(pattern, text):
        url = next(g for g in groups if g).strip().lstrip('/')
        if url and not re.match(r'^(https?:|mailto:|tel:|data:|\./?$)', url):
            found.add(url)
    return found


def main():
    files = set(PAGES) | set(FILES)
    for folder, patterns in FOLDERS:
        for pattern in patterns:
            files |= {p.relative_to(ROOT).as_posix() for p in (ROOT / folder).glob(pattern)}
    for name in PAGES + ['styles.css']:
        files |= referenced(name)
    missing = sorted(f for f in files if not (ROOT / f).is_file())
    if missing:
        sys.exit(f'Fichiers introuvables : {", ".join(missing)}')
    out = ROOT / 'ar-renovation-site.zip'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(files):
            z.write(ROOT / f, f)
    total = sum((ROOT / f).stat().st_size for f in files)
    print(f'{out.name} : {len(files)} fichiers, {total / 1e6:.1f} Mo ({out.stat().st_size / 1e6:.1f} Mo compressé)')
    for f in sorted(files):
        print('  ', f)


if __name__ == '__main__':
    main()
