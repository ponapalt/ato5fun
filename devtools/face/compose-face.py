"""compose-face.py - make a face part (shell/master/face<N>.png) from a generated image.

The generated image (the AI's redraw of head.png from `make-face.ps1 prepare`) is
  1. registered to surface0 (ECC affine, fitted on the hair around the face, at 4x),
  2. masked where it differs from surface0 (not a fixed ellipse): the mask covers both the
     lines of the new face and the lines of surface0 that the new face does not have,
     so no eyebrow or eye of surface0 shows through,
  3. given an alpha with an opaque core and a feather only outside it, where the two images agree.
The part is transparent outside the changed area. Its top left is the top left of surface0, and the
transparent columns on the right and rows at the bottom are cut off (trim). surfaces.txt lays it over
surface0 (element0 surface0.png, element1 face<N>.png, both overlay at 0,0), so SSP composes the
surface; outside the face it is surface0 itself. The part only covers opaque pixels of surface0.
devtools/flatten-surface.py draws a composed surface as a single image.

Usage (from the ghost root):
  python devtools/face/compose-face.py <generated.png> --surface 26     (writes shell/master/face26.png)
  python devtools/face/compose-face.py <generated.png> --out <png>       (the composed surface, to try it)
  python devtools/face/compose-face.py <generated.png> --surface 7 --extra 138,56,26,28
  python devtools/face/compose-face.py <full-body.png> --surface 20 --full --nudge 0,-5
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
#   nudge: (dx,dy) to move the eyes and mouth after registration (see move_features)
#   erase: a grayscale mask in devtools/face/src (top left = top left of the surface) that takes alpha
#          away from the part: 255 erases, 0 keeps (for 20 it was taken from a hand edit of face20.png)
RECIPES = {
    1: {}, 2: {}, 3: {'extra': ['138,56,26,28']}, 4: {}, 5: {}, 6: {},
    7: {'extra': ['138,56,26,28']}, 8: {}, 9: {},
    20: {'full': True, 'nudge': (0.0, -5.0), 'erase': 'surface20-erase.png'}, 21: {}, 22: {}, 23: {}, 24: {}, 25: {},
}

# Where the eyes and mouth of the registered surface20 source are (surface coordinates, before nudge).
# The full-body image has the hair registered to surface0, but its face sits lower, so its eyes come
# about 5px below surface0's lower lids. Ellipse center x, center y, radius x, radius y.
NUDGE_AREAS = [(106, 105, 14, 8), (147, 96, 13, 7), (130, 118.5, 6, 4.5)]


def move_features(gen, base, nudge):
    """Move the eyes and mouth (NUDGE_AREAS) of gen by nudge, leaving the hair and the face outline.

    Where a feature was and no longer is, surface0's skin is used (surface0 has no eye or mouth there).
    """
    H, W = gen.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    src = np.zeros((H, W), np.uint8)
    for x, y, rx, ry in NUDGE_AREAS:
        src |= ((((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2) < 1).astype(np.uint8)
    M = np.float32([[1, 0, nudge[0]], [0, 1, nudge[1]]])
    dst = cv2.warpAffine(src * 255, M, (W, H), flags=cv2.INTER_NEAREST) > 0
    ws = cv2.GaussianBlur(src.astype(np.float32), (0, 0), 0.8)[..., None]
    clean = ws * base + (1 - ws) * gen
    moved = cv2.warpAffine(gen, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w = cv2.GaussianBlur(dst.astype(np.float32), (0, 0), 0.8)[..., None]
    return w * moved + (1 - w) * clean


def trim(part):
    """Cut the fully transparent columns on the right and rows at the bottom of a part.

    The top left stays at the top left of the surface, so the part is still laid at 0,0.
    """
    box = part.getchannel('A').getbbox()
    return part.crop((0, 0, box[2], box[3])) if box else part


def to_rgb(rgba):
    a = rgba[..., 3:4] / 255.0
    return rgba[..., :3] * a + 255 * (1 - a)


def compose(src_path, out_path, base_path, extra=(), full=False, thr=22.0, speck=4, feather=1.5, nudge=None,
            flat=False, erase=None):
    """Write the face part to out_path (or, with flat, the whole surface as SSP will show it)."""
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
    if nudge:
        gen = move_features(gen, base, nudge)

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
    if erase:
        em = np.asarray(Image.open(erase).convert('L'), np.float32) / 255
        full_em = np.zeros((H, W), np.float32)
        h, w = min(H, em.shape[0]), min(W, em.shape[1])
        full_em[:h, :w] = em[:h, :w]
        a = a * (1 - full_em)

    # the part: the new face with the blend weight as its alpha, transparent elsewhere, laid on surface0 at 0,0
    # (surfaces.txt lays it over surface0 with element ... overlay at 0,0; a only covers opaque pixels of surface0)
    a8 = np.where(a > 0.002, np.clip(a * 255 + 0.5, 0, 255), 0).astype(np.uint8)
    rgb = np.where((a8 > 0)[..., None], np.clip(gen + 0.5, 0, 255), 0).astype(np.uint8)
    part = np.dstack([rgb, a8])
    res = np.asarray(Image.alpha_composite(Image.fromarray(base8, 'RGBA'), Image.fromarray(part, 'RGBA')))
    if flat:
        Image.fromarray(res, 'RGBA').save(out_path)
    else:
        trim(Image.fromarray(part, 'RGBA')).save(out_path)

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
    ap.add_argument('--nudge', help='dx,dy to move the eyes and mouth in NUDGE_AREAS (surface20 layout)')
    ap.add_argument('--erase', help='grayscale png: 255 takes the part away there, 0 keeps it')
    ap.add_argument('--base', default=os.path.join(SHELL, 'surface0.png'))
    ap.add_argument('--all', action='store_true', help='rebuild every face in RECIPES from devtools/face/src')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    jobs = []
    if a.all:
        for n, r in RECIPES.items():
            jobs.append((os.path.join(SRC_DIR, f'surface{n}.png'), os.path.join(SHELL, f'face{n}.png'),
                         r.get('extra', []), r.get('full', False), r.get('nudge'), False,
                         os.path.join(SRC_DIR, r['erase']) if 'erase' in r else None))
        a.force = True
    else:
        if not a.generated:
            ap.error('give <generated.png> or --all')
        if a.out:
            out, flat = a.out, True
        elif a.surface is not None:
            out, flat = os.path.join(SHELL, f'face{a.surface}.png'), False
        else:
            ap.error('give --surface <number> or --out <png>')
        nudge = tuple(map(float, a.nudge.split(','))) if a.nudge else None
        jobs.append((a.generated, out, a.extra, a.full, nudge, flat, a.erase))

    for src, out, extra, full, nudge, flat, erase in jobs:
        if os.path.exists(out) and not a.force:
            sys.exit(f'{out} already exists. Add --force to overwrite it.')
        print(json.dumps(compose(src, out, a.base, extra, full, nudge=nudge, flat=flat, erase=erase)))


if __name__ == '__main__':
    main()
