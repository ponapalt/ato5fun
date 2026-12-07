"""flatten-surface.py - draw a surface of shell/master as SSP composes it from its element lines.

The faces of \\0 (surface1-9, 20-25) and surface11 of \\1 are not whole images in the shell: their
definitions in surfaces.txt lay a face part (face<N>.png) over surface0 / surface10 with element.
The tools that draw icons, menus and the thumbnail from a surface call this script to get the whole
picture. Only the overlay method is supported (it is the only one the shell uses). A surface without
element lines is surface<N>.png itself.

Usage (from the ghost root):
  python devtools/flatten-surface.py 21 <out.png>
  python devtools/flatten-surface.py 20 <out.png> --shell shell/master

Needs Python 3 with Pillow.
"""
import argparse
import os
import re
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def surface_ids(spec):
    """'surface.append1' / 'surface0,1,20-25' -> set of ids."""
    spec = re.sub(r'^surface(\.append)?', '', spec)
    ids = set()
    for part in spec.split(','):
        part = part.strip()
        if re.fullmatch(r'\d+-\d+', part):
            a, b = map(int, part.split('-'))
            ids.update(range(a, b + 1))
        elif part.isdigit():
            ids.add(int(part))
    return ids


def elements(shell, n):
    """The element lines of surface n, in element id order: [(id, method, file, x, y)]."""
    path = os.path.join(shell, 'surfaces.txt')
    with open(path, encoding='utf-8-sig') as f:
        lines = [ln.strip() for ln in f]
    found = {}
    header = None
    inside = False
    for ln in lines:
        if ln.startswith('//') or not ln:
            continue
        if ln == '{':
            inside = True
            continue
        if ln == '}':
            inside = False
            header = None
            continue
        if not inside:
            header = ln
            continue
        if header and header.startswith('surface') and n in surface_ids(header):
            m = re.match(r'element(\d+),([^,]+),([^,]+),(-?\d+),(-?\d+)', ln)
            if m:
                found[int(m.group(1))] = (m.group(2), m.group(3), int(m.group(4)), int(m.group(5)))
    return [(i,) + found[i] for i in sorted(found)]


def flatten(shell, n):
    els = elements(shell, n)
    if not els:
        return Image.open(os.path.join(shell, f'surface{n}.png')).convert('RGBA')
    canvas = None
    for i, method, name, x, y in els:
        if method not in ('overlay', 'base'):
            sys.exit(f'surface{n}: element{i} uses {method}, which this script does not draw')
        img = Image.open(os.path.join(shell, name)).convert('RGBA')
        if canvas is None:
            canvas = Image.new('RGBA', (img.width + x, img.height + y), (0, 0, 0, 0))
        canvas.alpha_composite(img, (x, y))
    return canvas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('surface', type=int)
    ap.add_argument('out')
    ap.add_argument('--shell', default=os.path.join(ROOT, 'shell', 'master'))
    a = ap.parse_args()
    flatten(a.shell, a.surface).save(a.out)


if __name__ == '__main__':
    main()
