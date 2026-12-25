"""make-site-images.py - draw the images of the introduction site (site/img/).

Makes, from shell/master/ (composed as SSP does, by devtools/flatten-surface.py):
  s0.png s20.png s21.png   whole figures of Ato5fun-chan (231 x 460)
  s10.png s11.png          whole figures of Okidokei-yu (117 x 160)
  f<N>.png                 face icons (the face of surface N, 240 x 240, from devtools/svg/surfaces/; Okidokei-yu 120 x 120)
  ogp.png                  the share image for OGP / Twitter Card (1200 x 630)
  favicon.png              the tab icon (surface0's face, 64 x 64)

The OGP image has the same look as thumbnail.png (devtools/thumbnail/make-thumbnail.ps1): a bedtime sky,
a crescent moon, a dashed pink seam, the title column and the little "five minutes left" plate.
The Japanese text is in this file because Pillow draws it from UTF-8 strings.

Usage (from the ghost root):
  python devtools/site/make-site-images.py
  python devtools/site/make-site-images.py --out site/img

Needs Python 3 with Pillow, and the Windows fonts UD Digi Kyokasho N and Georgia (C:/Windows/Fonts).
"""
import argparse
import math
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FLATTEN = os.path.join(ROOT, 'devtools', 'flatten-surface.py')
FONTS = 'C:/Windows/Fonts'

# palette (the same as the balloon, the menu and the thumbnail)
SKY_TOP = (30, 24, 58)
SKY_BOTTOM = (66, 52, 112)
INK = (246, 242, 255)
INK_SOFT = (196, 186, 228)
MOON = (244, 206, 120)
PINK = (236, 145, 186)
LAVENDER = (160, 128, 210)
CREAM = (254, 248, 238)
WOOD = (190, 125, 88)
WALNUT = (92, 56, 38)

FACES = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 20, 21, 22, 23, 24, 25]
FIGURES = [0, 20, 21, 10, 11]
FACE_BOX = (57, 22, 193, 158)  # the face icons: left, top, right, bottom in the shell's pixels


def flatten(n, path):
    r = subprocess.run([sys.executable, FLATTEN, str(n), path], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit('flatten-surface.py failed for %d: %s' % (n, r.stderr))
    return Image.open(path).convert('RGBA')


def font(name, size, index=0):
    return ImageFont.truetype(os.path.join(FONTS, name), size, index=index)


def tracked(draw, text, fnt, fill, cx, y, track):
    """Draws text centered at cx with letter spacing; returns the width."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + track * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + track
    return total


def star(draw, cx, cy, r, fill):
    k = r * 0.32
    pts = [(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k),
           (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)]
    draw.polygon(pts, fill=fill)


def dashed_round_rect(draw, box, radius, dash, gap, fill, width):
    """A dashed stitch along a rounded rectangle."""
    l, t, r, b = box
    pts = []
    def arc(cx, cy, a0, a1):
        steps = 24
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    arc(l + radius, t + radius, 180, 270)
    arc(r - radius, t + radius, 270, 360)
    arc(r - radius, b - radius, 0, 90)
    arc(l + radius, b - radius, 90, 180)
    pts.append(pts[0])
    run = 0.0
    on = True
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        pos = 0.0
        while pos < seg:
            limit = (dash if on else gap) - run
            step = min(limit, seg - pos)
            if on:
                ax = x0 + (x1 - x0) * pos / seg
                ay = y0 + (y1 - y0) * pos / seg
                bx = x0 + (x1 - x0) * (pos + step) / seg
                by = y0 + (y1 - y0) * (pos + step) / seg
                draw.line([(ax, ay), (bx, by)], fill=fill, width=width)
            pos += step
            run += step
            if run >= (dash if on else gap) - 1e-6:
                run = 0.0
                on = not on


def make_ogp(out, sakura, clock):
    S = 2  # supersample
    W, H = 1200, 630
    img = Image.new('RGB', (W * S, H * S))
    px = img.load()
    # sky
    sky = Image.new('RGB', (1, H * S))
    for y in range(H * S):
        t = y / (H * S - 1)
        sky.putpixel((0, y), tuple(int(SKY_TOP[i] + (SKY_BOTTOM[i] - SKY_TOP[i]) * t) for i in range(3)))
    img = sky.resize((W * S, H * S))
    img = img.convert('RGBA')

    # glow behind the characters, like a night light
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-40 * S, 90 * S, 700 * S, 760 * S), fill=(200, 180, 255, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
    img = Image.alpha_composite(img, glow)

    d = ImageDraw.Draw(img, 'RGBA')

    # stars (a fixed seed, kept off the title column)
    rnd = random.Random(505)
    for _ in range(70):
        x = 30 + rnd.random() * 1140
        y = 26 + rnd.random() * 580
        if 700 < x < 1160 and 90 < y < 560:
            continue
        r = 1.2 + rnd.random() * 2.2
        a = 90 + rnd.randint(0, 140)
        if rnd.randint(0, 4) == 0:
            star(d, x * S, y * S, r * 2.4 * S, INK + (a,))
        else:
            d.ellipse(((x - r / 2) * S, (y - r / 2) * S, (x + r / 2) * S, (y + r / 2) * S), fill=INK + (a,))

    # crescent moon, top left, with a halo
    mx, my, mr = 120, 108, 44
    halo = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse(((mx - mr * 2.2) * S, (my - mr * 2.2) * S, (mx + mr * 2.2) * S, (my + mr * 2.2) * S),
                                 fill=MOON + (70,))
    halo = halo.filter(ImageFilter.GaussianBlur(26 * S))
    img = Image.alpha_composite(img, halo)
    moon = Image.new('L', img.size, 0)
    md = ImageDraw.Draw(moon)
    md.ellipse(((mx - mr) * S, (my - mr) * S, (mx + mr) * S, (my + mr) * S), fill=255)
    md.ellipse(((mx - mr * 0.55) * S, (my - mr * 1.3) * S, (mx - mr * 0.55 + 2 * mr) * S, (my - mr * 1.3 + 2 * mr) * S), fill=0)
    img.paste(Image.new('RGBA', img.size, MOON + (255,)), (0, 0), moon)
    d = ImageDraw.Draw(img, 'RGBA')

    # seam: a dashed pink stitch inside the edge
    dashed_round_rect(d, (18 * S, 18 * S, (W - 18) * S, (H - 18) * S), 46 * S, 6 * S, 4.4 * S, PINK + (210,), int(2.6 * S))

    # characters
    def paste_fig(fig, cx, bottom, height):
        w = round(fig.width * height / fig.height)
        f = fig.resize((w * S, round(height * S)), Image.LANCZOS)
        img.alpha_composite(f, (round(cx * S - f.width / 2), round(bottom * S - f.height)))

    ground = 596
    sh = 560
    paste_fig(sakura, 300, ground, sh)
    # the clock keeps its size relative to her (the shell images are drawn at the same scale)
    paste_fig(clock, 520, ground - 8, sh * clock.height / sakura.height * 1.15)
    d = ImageDraw.Draw(img, 'RGBA')

    # zzZ over her head
    fz = ImageFont.truetype(os.path.join(FONTS, 'georgiai.ttf'), 1)
    for ch, size, x, y in (('z', 26, 430, 108), ('z', 34, 452, 78), ('Z', 46, 482, 38)):
        fz = ImageFont.truetype(os.path.join(FONTS, 'georgiai.ttf'), size * S)
        d.text((x * S, y * S), ch, font=fz, fill=INK_SOFT + (205,))

    # title column
    tx = 905
    f_kicker = font('UDDigiKyokashoN-R.ttc', 25 * S)
    f_title = font('UDDigiKyokashoN-B.ttc', 74 * S)
    f_latin = font('georgiai.ttf', 29 * S)
    f_quote = font('UDDigiKyokashoN-R.ttc', 28 * S)
    f_pill = font('BIZ-UDGothicB.ttc', 28 * S)
    f_foot = font('UDDigiKyokashoN-R.ttc', 21 * S)

    tracked(d, '終了させてくれない寝ぼすけ令嬢', f_kicker, INK_SOFT + (255,), tx * S, 100 * S, 3 * S)
    tracked(d, 'あと5分ちゃん', f_title, INK + (255,), tx * S, 146 * S, 2 * S)
    tracked(d, 'five more minutes, please...', f_latin, PINK + (255,), tx * S, 262 * S, 1 * S)

    dy = 330
    dashed = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dashed)
    for x0, x1 in ((tx - 176, tx - 26), (tx + 26, tx + 176)):
        x = x0
        while x < x1:
            dd.line([(x * S, dy * S), (min(x + 4.4, x1) * S, dy * S)], fill=LAVENDER + (190,), width=int(2.2 * S))
            x += 8.6
    img = Image.alpha_composite(img, dashed)
    d = ImageDraw.Draw(img, 'RGBA')
    star(d, tx * S, dy * S, 11 * S, MOON + (255,))

    tracked(d, '「終了ですの？', f_quote, INK_SOFT + (255,), tx * S, 352 * S, 1 * S)
    tracked(d, 'あと5分だけ、いてくださいませ。」', f_quote, INK_SOFT + (255,), tx * S, 396 * S, 1 * S)

    # a small wooden plate with the remaining time, like the clock's display
    pw, ph = 230, 56
    px0, py0 = tx - pw / 2, 466
    d.rounded_rectangle((px0 * S, py0 * S, (px0 + pw) * S, (py0 + ph) * S), radius=15 * S, fill=CREAM + (255,), outline=WOOD + (255,), width=int(5 * S))
    tracked(d, 'あと 05:00', f_pill, WALNUT + (255,), tx * S, (py0 + 11) * S, 2 * S)

    tracked(d, '伺か ghost  /  SHIORI: YAYA', f_foot, INK_SOFT + (190,), tx * S, 570 * S, 1 * S)

    img = img.convert('RGB').resize((W, H), Image.LANCZOS)
    img.save(out, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'site', 'img'))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        surf = {}
        for n in sorted(set(FACES + FIGURES + [10, 11])):
            surf[n] = flatten(n, os.path.join(tmp, 'surface%d.png' % n))

        for n in FIGURES:
            surf[n].save(os.path.join(args.out, 's%d.png' % n), optimize=True)

        for n in FACES:
            # close to the face, so that the expression can be read (136 x 136 of the shell).
            # Cut from the 4x drawing, because the shell's own pixels would look blurred at this size
            big = Image.open(os.path.join(ROOT, 'devtools', 'svg', 'surfaces', 'surface%02d.png' % n)).convert('RGBA')
            head = big.crop(tuple(v * 4 for v in FACE_BOX)).resize((240, 240), Image.LANCZOS)
            head.save(os.path.join(args.out, 'f%d.png' % n), optimize=True)
        for n in (10, 11):
            clk = surf[n]
            # the upper part of the clock: face and top ornament (117 x 117)
            clk.crop((0, 0, clk.width, clk.width)).resize((120, 120), Image.LANCZOS).save(
                os.path.join(args.out, 'f%d.png' % n), optimize=True)

        surf[0].crop((30, 14, 214, 198)).resize((64, 64), Image.LANCZOS).save(
            os.path.join(args.out, 'favicon.png'), optimize=True)

        make_ogp(os.path.join(args.out, 'ogp.png'), surf[20], surf[10])
    print('wrote', args.out)


if __name__ == '__main__':
    main()
