"""compose-face.py - paste only the face of a generated image onto surface0.

The generated image (the AI's redraw of head.png from `make-face.ps1 prepare`) is
  1. registered to surface0 (ECC affine, fitted on the hair around the face, at 4x),
  2. masked where it differs from surface0 (not a fixed ellipse): the mask covers both the
     lines of the new face and the lines of surface0 that the new face does not have,
     so no eyebrow or eye of surface0 shows through,
  3. blended with an opaque core and a feather only outside it, where the two images agree.
Outside the changed area the result is identical to surface0, and the alpha is always surface0's.

Usage (from the ghost root):
  python devtools/face/compose-face.py <generated.png> --surface 26
  python devtools/face/compose-face.py <generated.png> --out <png>       (try somewhere else)
  python devtools/face/compose-face.py <generated.png> --surface 7 --extra 138,56,26,28
  python devtools/face/compose-face.py --all                             (rebuild every face from devtools/face/src)

Needs Python 3 with numpy, opencv-python and Pillow.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(ROOT, 'devtools', 'face', 'src')
SHELL = os.path.join(ROOT, 'shell', 'master')

# Geometry of head.png: surface0 cut at (40,20) 176x176, scaled to 1024x1024.
HEAD_X, HEAD_Y, HEAD_SIZE = 40, 20, 176
# Face region (surface coordinates) where the mask may be. Ellipse center x, center y, radius x, radius y.
FACE = (131, 102, 58, 50)
Z = 4  # registration scale

# How each surface is made from devtools/face/src/surface<N>.png.
#   extra: ellipses (x,y,w,h) also allowed, for marks drawn outside the face
#   full:  the source is the 1024x1536 full-body image of an earlier shell (only surface20)
RECIPES = {
    1: {}, 2: {}, 3: {'extra': ['138,56,26,28']}, 4: {}, 5: {}, 6: {},
    7: {'extra': ['138,56,26,28']}, 8: {}, 9: {},
    20: {'full': True}, 21: {}, 22: {}, 23: {}, 24: {}, 25: {},
}


def to_rgb(rgba):
    a = rgba[..., 3:4] / 255.0
    return rgba[..., :3] * a + 255 * (1 - a)


def compose(src_path, out_path, base_path, extra=(), full=False, thr=22.0, speck=4, feather=1.5):
    base8 = np.asarray(Image.open(base_path).convert('RGBA'))
    H, W = base8.shape[:2]
    alpha = base8[..., 3].astype(np.float32)
    base = to_rgb(base8.astype(np.float32))
    s = to_rgb(np.asarray(Image.open(src_path).convert('RGBA')).astype(np.float32))

    # initial placement: surface = k * source + t
    if full:
        k, t = 0.305, (-31.0, -3.0)
    else:
        k, t = HEAD_SIZE / s.shape[1], (float(HEAD_X), float(HEAD_Y))
    A = np.array([[k * Z, 0, t[0] * Z], [0, k * Z, t[1] * Z]], np.float32)

    # register on the hair, cap and collar around the face (the face itself is what changed)
    base4 = cv2.resize(base, (W * Z, H * Z), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:H * Z, 0:W * Z] / Z
    face4 = (((xx - 131) / 52) ** 2 + ((yy - 106) / 46) ** 2) < 1
    box4 = (xx > 45) & (xx < 215) & (yy > 25) & (yy < 190)
    opaque4 = cv2.resize(alpha, (W * Z, H * Z), interpolation=cv2.INTER_NEAREST) > 250
    reg_mask = (box4 & ~face4 & opaque4).astype(np.uint8)
    g4 = cv2.warpAffine(s, A, (W * Z, H * Z), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    gray = lambda x: cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), (0, 0), 2)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        cc, warp = cv2.findTransformECC(gray(base4), gray(g4), warp, cv2.MOTION_AFFINE,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), reg_mask, 5)
    except cv2.error:
        cc = -1.0
    inv = (np.linalg.inv(np.vstack([A, [0, 0, 1]])) @ np.vstack([warp, [0, 0, 1]]))[:2].astype(np.float32)
    al4 = cv2.warpAffine(s, inv, (W * Z, H * Z), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                         borderValue=(255, 255, 255))
    gen = cv2.resize(al4, (W, H), interpolation=cv2.INTER_AREA)

    # where the mask may be
    y1, x1 = np.mgrid[0:H, 0:W]
    cx, cy, rx, ry = FACE
    allowed = (((x1 - cx) / rx) ** 2 + ((y1 - cy) / ry) ** 2) < 1
    for e in extra:
        ex, ey, ew, eh = map(float, e.split(','))
        allowed |= (((x1 - ex - ew / 2) / (ew / 2)) ** 2 + ((y1 - ey - eh / 2) / (eh / 2)) ** 2) < 1
    allowed &= cv2.erode((alpha >= 255).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0

    # mask: where the generated face differs from surface0 (thin 1px lines included)
    d = np.abs(cv2.GaussianBlur(gen, (0, 0), 0.8) - cv2.GaussianBlur(base, (0, 0), 0.8)).max(axis=2)
    lw = np.array([0.299, 0.587, 0.114], np.float32)
    dl = np.abs(gen @ lw - base @ lw)
    m = (((d > thr) | (dl > thr + 8)) & allowed).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= speck:
            keep[lab == i] = 1
    m = keep
    ff = (1 - m).copy()
    cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (0, 0), 2)
    m = np.where(ff == 1, 1, m).astype(np.uint8)  # fill holes
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) & allowed.astype(np.uint8)

    # blend: opaque core, feather only outward
    soft = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(np.float32),
                            (0, 0), feather)
    a = np.maximum(m.astype(np.float32), soft)
    edge = cv2.GaussianBlur(cv2.erode(allowed.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32),
                            (0, 0), 1.0) * allowed
    a = np.minimum(a, edge)
    out = np.clip(a[..., None] * gen + (1 - a[..., None]) * base + 0.5, 0, 255)
    res = np.dstack([out, alpha]).astype(np.uint8)
    res = np.where((a > 0.002)[..., None], res, base8)
    res[..., 3] = base8[..., 3]
    Image.fromarray(res, 'RGBA').save(out_path)

    changed = np.abs(res.astype(int) - base8.astype(int)).max(axis=2) > 0
    ys, xs = np.nonzero(changed)
    # surface0 lines that the new face does not have, but that still show in the result
    lum = lambda x: x[..., :3].astype(np.float32) @ lw
    ghost = allowed & (lum(base) < lum(gen) - 35) & (lum(res) < lum(gen) - 20)
    return {
        'out': os.path.relpath(out_path, ROOT),
        'ecc': round(float(cc), 4),
        'shift': [round(float(warp[0, 2]) / Z, 2), round(float(warp[1, 2]) / Z, 2)],
        'changed': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
        'ghost_px': int(ghost.sum()),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('generated', nargs='?')
    ap.add_argument('--surface', type=int)
    ap.add_argument('--out')
    ap.add_argument('--extra', action='append', default=[], help='x,y,w,h ellipse also allowed (surface coordinates)')
    ap.add_argument('--full', action='store_true', help='the source is the 1024x1536 full-body image')
    ap.add_argument('--base', default=os.path.join(SHELL, 'surface0.png'))
    ap.add_argument('--all', action='store_true', help='rebuild every face in RECIPES from devtools/face/src')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    jobs = []
    if a.all:
        for n, r in RECIPES.items():
            jobs.append((os.path.join(SRC_DIR, f'surface{n}.png'), os.path.join(SHELL, f'surface{n}.png'),
                         r.get('extra', []), r.get('full', False)))
        a.force = True
    else:
        if not a.generated:
            ap.error('give <generated.png> or --all')
        out = a.out or (os.path.join(SHELL, f'surface{a.surface}.png') if a.surface is not None else None)
        if not out:
            ap.error('give --surface <number> or --out <png>')
        jobs.append((a.generated, out, a.extra, a.full))

    for src, out, extra, full in jobs:
        if os.path.exists(out) and not a.force:
            sys.exit(f'{out} already exists. Add --force to overwrite it.')
        print(json.dumps(compose(src, out, a.base, extra, full)))


if __name__ == '__main__':
    main()
