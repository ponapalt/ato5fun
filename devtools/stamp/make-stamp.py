"""スタンプ帳プラグイン用のスタンプを描く。出力: ghost/master/stamp/stamp1.png ～ stamp3.png（32x32、24bit PNG）

python devtools/stamp/make-stamp.py

絵柄は、5分を指す時計。1 = 押しながら寝たので左半分だけ、2 = 続きを重ねたらななめ（TILT 度）、3 = 完成。
左上 1px の色が、スタンプ帳の中で透明になる。押すのは ghost/master/dic/ato5/stamp.dic。
置き時計ゅうが傾きを度で言うので、TILT を変えたら台詞も直す。
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[2] / 'ghost/master/stamp'
S = 16                      # 描くときの倍率
TILT = 25
PAPER = (251, 247, 240)
INK = (108, 88, 168)        # お嬢のすみれ色
FAINT = (190, 178, 220)     # かすれ、前に押した跡
DROOL = (126, 190, 226)


def pt(cx, cy, r, deg):
    a = math.radians(deg - 90)
    return (cx + r * math.cos(a)) * S, (cy + r * math.sin(a)) * S


def ring(d, r, w, ink):
    d.ellipse([(16 - r) * S, (16 - r) * S, (16 + r) * S, (16 + r) * S], outline=ink, width=round(w * S))


def clock(ink, tilt=0):
    """5分を指す時計（12時0分の5分過ぎ）"""
    im = Image.new('RGB', (32 * S, 32 * S), PAPER)
    d = ImageDraw.Draw(im)
    ring(d, 14.2, 2.0, ink)
    for h in range(12):
        big = h % 3 == 0
        d.line([pt(16, 16, 11.4, h * 30 + tilt), pt(16, 16, 9.2 if big else 10.2, h * 30 + tilt)], fill=ink, width=round((1.5 if big else 1.0) * S))
    d.pieslice([5.6 * S, 5.6 * S, 26.4 * S, 26.4 * S], tilt - 90, tilt - 60, fill=FAINT)      # あと5分のぶん
    for deg, r, w in ((2.5, 6.2, 2.4), (30, 9.6, 1.8)):
        d.line([(16 * S, 16 * S), pt(16, 16, r, deg + tilt)], fill=ink, width=round(w * S))
    d.ellipse([14.4 * S, 14.4 * S, 17.6 * S, 17.6 * S], fill=ink)
    return im


def half():
    im = Image.new('RGB', (32 * S, 32 * S), PAPER)
    mask = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(mask)
    d.polygon([(0, 0), (19.5 * S, 0), (13.5 * S, 32 * S), (0, 32 * S)], fill=255)
    im.paste(clock(INK), (0, 0), mask)
    d = ImageDraw.Draw(im)
    for y in (12.5, 16, 19.5):                                             # 寝ながら引きずった、かすれ
        x = 19.5 - (y / 32) * 6
        d.line([((x + 0.6) * S, y * S), ((x + 7.5 - abs(y - 16)) * S, (y + 1.0) * S)], fill=FAINT, width=round(0.9 * S))
    return im


def tilted():
    im = clock(INK, TILT)
    d = ImageDraw.Draw(im)
    d.polygon([(26.5 * S, 20.5 * S), (29.6 * S, 26.4 * S), (23.4 * S, 26.4 * S)], fill=DROOL)     # よだれ
    d.ellipse([23.2 * S, 23.6 * S, 29.8 * S, 30.2 * S], fill=DROOL)
    d.ellipse([24.7 * S, 26.0 * S, 26.3 * S, 28.2 * S], fill=PAPER)
    return im


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for i, im in enumerate((half(), tilted(), clock(INK)), 1):
        im = im.resize((32, 32), Image.LANCZOS)
        im.putpixel((0, 0), PAPER)
        im.save(OUT / f'stamp{i}.png', optimize=True)
        print(OUT / f'stamp{i}.png')
