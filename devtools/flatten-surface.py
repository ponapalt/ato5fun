"""flatten-surface.py - draw a surface of shell/master as SSP composes it from its element lines.

The faces of \\0 (surface1-9, 20-25) and surface11 of \\1 are not whole images in the shell: their
definitions in surfaces.txt lay a face part (face<N>.png) over surface0 / surface10 with element.
The tools that draw icons, menus and the thumbnail from a surface call this script to get the whole
picture. Only the overlay method is supported (it is the only one the shell uses). A surface without
element lines is surface<N>.png itself. The dressing-up parts that are on by default (sakura.bindgroup*.default,1
or kero.bindgroup*.default,1 in descript.txt: the nightcap, the round ornament of the clock) are added,
because surface0.png has no cap and surface10.png no ornament; --bare leaves them out. The top 64 rows of the
clock are empty room for the ornaments that pop up, so they are cut off (--room keeps them).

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

ROOM = {10: 64, 11: 64}  # surfaces of \\1 -> empty rows at the top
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


def body(shell, n):
    """The lines written in the definitions of surface n."""
    path = os.path.join(shell, 'surfaces.txt')
    with open(path, encoding='utf-8-sig') as f:
        lines = [ln.strip() for ln in f]
    found = []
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
            found.append(ln)
    return found


def elements(shell, n):
    """The element lines of surface n, in element id order: [(id, method, file, x, y)]."""
    found = {}
    for ln in body(shell, n):
        m = re.match(r'element(\d+),([^,]+),([^,]+),(-?\d+),(-?\d+)', ln)
        if m:
            found[int(m.group(1))] = (m.group(2), m.group(3), int(m.group(4)), int(m.group(5)))
    return [(i,) + found[i] for i in sorted(found)]


def default_parts(shell, n):
    """The surfaces that the dressing-up parts on by default lay over surface n: [(method, surface, x, y)]."""
    with open(os.path.join(shell, 'descript.txt'), encoding='utf-8-sig') as f:
        on = {int(i) for i in re.findall(r'^%s\.bindgroup(\d+)\.default,1\s*$' % ('kero' if n in ROOM else 'sakura'), f.read(), re.M)}
    found = []
    for ln in body(shell, n):
        m = re.match(r'animation(\d+)\.pattern(\d+),(add|overlay|bind|interpolate),(\d+),-?\d+,(-?\d+),(-?\d+)', ln)
        if m and int(m.group(1)) in on:
            found.append((int(m[1]), int(m[2]), m[3], int(m[4]), int(m[5]), int(m[6])))
    return [p[2:] for p in sorted(found)]


def flatten(shell, n, dressed=True, room=False):
    canvas = compose(shell, n)
    for method, part, x, y in default_parts(shell, n) if dressed else ():
        layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        layer.alpha_composite(compose(shell, part), (x, y))
        # interpolate shows the part only where the surface is transparent: the part goes behind
        canvas = Image.alpha_composite(*((layer, canvas) if method == 'interpolate' else (canvas, layer)))
    return canvas if room or n not in ROOM else canvas.crop((0, ROOM[n], canvas.width, canvas.height))


def compose(shell, n):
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
    ap.add_argument('--bare', action='store_true', help='without the dressing-up parts')
    ap.add_argument('--room', action='store_true', help='keep the empty rows above the clock')
    a = ap.parse_args()
    flatten(a.shell, a.surface, not a.bare, a.room).save(a.out)


if __name__ == '__main__':
    main()
