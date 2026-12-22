"""あと5分ちゃんの着せ替え。パジャマの色と柄。

python outfits.py            見本 outfits.png（全部のパジャマと、ナイトキャップを外した姿）を描く
python outfits.py 32 --bare  番号のパジャマだけを <番号>.png に描く（--bare は帽子なし。出力はコミットしない）

形は素の絵（ato5.py）の部位と同じで、OUTFITS には、違う所（色 palette、柄 weave、部位の差し替え swap）だけを書く。
番号は、シェルの着せ替えの番号（surfaces.txt の animation、descript.txt の bindgroup）と同じ。
素の絵より小さくは描けない（シェルでは、素の絵の上に重ねるため）。
"""
import math
import os
import random
import sys
import ato5 as a
from pen import *

C = a.C
IN, line = a.IN, a.line

# 布の面ごとの、布目の傾き（度）。縞や格子を、腕や脚の向きに合わせる
GRAIN = {'shirt': 0, 'pants-left': 2, 'pants-right': -5, 'sleeve-left': 11, 'cuff-left': 18, 'sleeve-right': -22, 'forearm': 76, 'cuff-right': 96}


def tile(w, h, body, deg=0, at=(0, 0), op=1):
    """w × h の絵柄 body を、いまの面に敷きつめる。"""
    i = nid('p')
    defs.append(f'<pattern id="{i}" width="{w}" height="{h}" patternUnits="userSpaceOnUse" patternTransform="translate({at[0]} {at[1]}) rotate({deg})">{body}</pattern>')
    emit(f'<rect width="{W}" height="{H}" fill="url(#{i})" opacity="{op}"/>')


def rect(x, y, w, h, col, op=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" opacity="{op}"/>'


def dots(col, r=9, pitch=54):
    """水玉。"""
    q = pitch / 2
    body = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>' for x, y in ((q / 2, q / 2), (q * 1.5, q * 1.5)))
    return lambda panel: tile(pitch, pitch, body, GRAIN[panel])


def stripes(pitch, *bands):
    """縦縞。bands は (左端, 幅, 色)。"""
    body = ''.join(rect(x, 0, w, 40, c) for x, w, c in bands)
    return lambda panel: tile(pitch, 40, body, GRAIN[panel], (497, 0) if panel == 'shirt' else (0, 0))


def check(col, line, pitch=60):
    """格子。太い帯を縦横に重ね、あいだに細い線を通す。"""
    h = pitch / 2
    body = rect(0, 0, h, pitch, col, .5) + rect(0, 0, pitch, h, col, .5) + rect(h * 1.5 - 1.5, 0, 3, pitch, line, .8) + rect(0, h * 1.5 - 1.5, pitch, 3, line, .8)
    return lambda panel: tile(pitch, pitch, body, GRAIN[panel], (497, 0) if panel == 'shirt' else (0, 0))


def star(x, y, r, deg=0):
    return 'M' + 'L'.join(f'{x + k * math.sin(t):.1f} {y - k * math.cos(t):.1f}' for i in range(10)
                          for t, k in ((math.radians(36 * i + deg), r if i % 2 == 0 else r * .46),)) + 'Z'


def moon(x, y, r):
    return f'M{x + r * .35} {y - r * .94}A{r} {r} 0 1 0 {x + r * .94} {y + r * .35}A{r * .78} {r * .78} 0 0 1 {x + r * .35} {y - r * .94}Z'


def night(panel):
    """星と三日月。"""
    y, w = '#FFE08A', '#DDE3FF'
    body = ''.join(f'<path d="{d}" fill="{c}"/>' for d, c in ((moon(30, 34, 17), y), (star(92, 24, 12, 10), y), (star(66, 84, 14, -12), w), (star(18, 104, 9, 20), w), (moon(108, 100, 12), y)))
    body += ''.join(f'<circle cx="{x}" cy="{v}" r="2.8" fill="{w}"/>' for x, v in ((62, 46), (120, 58), (38, 72), (88, 118), (6, 66)))
    k = list(GRAIN).index(panel)
    tile(132, 130, body, GRAIN[panel] / 2, (k * 41 + 8, k * 29))


# ---------------------------------------------------------------- 囚人服
def jail(panel):
    """白黒の横縞。"""
    tile(40, 64, rect(0, 0, 40, 32, '#4A4656'), GRAIN[panel], (0, 12))


def digits(s, x, y, w, h, gap, col, lw):
    """線で書いた数字（0 と 5 だけ）。"""
    for c in s:
        d = {'0': f'M{x} {y}h{w}v{h}h{-w}Z', '5': f'M{x + w} {y}h{-w}v{h / 2}h{w}v{h / 2}h{-w}'}[c]
        stroke(d, col, lw)
        x += w + gap


def jail_buttons():
    """ボタンと、胸の番号札。番号は 005。"""
    a.buttons()
    with shape(P('428,686c 488,683c 489,727c 429,730c'), '#FFFDF6', C['line'], 3.6):
        digits('005', 437, 697, 9, 20, 8, C['line'], 4.6)


# ---------------------------------------------------------------- スーツ柄
def pinstripe(panel):
    if panel.startswith('cuff'):
        return
    tile(26, 40, rect(12, 0, 2.6, 40, '#8D97BE', .75), GRAIN[panel], (497, 0) if panel == 'shirt' else (0, 0))


def suit_front():
    """前身頃に刷った、ワイシャツ、ネクタイ、背広の襟。本物ではなく、柄。"""
    W_, S_ = '#FCFBFF', '#D9DBEE'
    with shape(P('440,560c 452,640 474,740 503,846c 540,760 580,660 612,560c 572,582 527,592 480,582'), W_, C['line'], IN):
        fill(P('440,560c 480,582 527,592 572,582 620,560c 610,610 560,632 520,640 480,628 450,600'), S_)
        fill(P('500,640 492,700 498,760 506,830 516,760 500,700'), S_, .8)
    # ネクタイ
    with shape(P('513,628c 536,628c 548,700 550,752 526,800c 506,768 500,744 505,700'), '#C8344F', C['line'], IN):
        for y in range(640, 820, 34):
            fill(P(f'490,{y + 22}c 560,{y - 14}c 560,{y - 3}c 490,{y + 33}c'), '#F2C75C')
        fill(P('506,624c 542,624c 538,648 520,652 508,644'), '#7E1B38', .55)
    # 背広の襟。左右とも、刻みのある形
    for d in ('436,572c 420,612 416,650 424,690c 446,684c 434,704c 456,770 480,816 503,850c 494,770 474,680 456,596c',
              '612,566c 640,620 644,660 632,700c 610,694c 622,716c 590,780 548,826 503,850c 530,780 570,680 592,596c'):
        with shape(P(d), C['cloth'], C['line'], IN):
            fill(P('440,570 470,680 503,850 480,800 456,700 440,640'), C['cloth_shade'], .7)
    # 下の 2 つだけが、ボタン
    for x, y in ((516, 896), (517, 985.5)):
        with shape(ellipse(x, y, 14, 14), '#2A2C44', C['line'], 3):
            fill(ellipse(x - 4, y - 4, 5, 4), '#8D97BE', .9)


def suit_collar():
    """とがった襟のワイシャツと、ネクタイの結び目。レースは付かない。"""
    W_, S_ = '#FCFBFF', '#D9DBEE'
    # 首の両わきの、背広の肩
    for d in ('412,540c 400,560 402,584 416,604 440,612 470,590c 480,540c', '586,540c 590,590 612,604 636,600 650,580 656,556 640,530c'):
        with shape(P(d), C['cloth'], None):
            pass
    line('416,604 428,588 440,574', a.HAIRLINE, .3, .5, op=.8)
    with shape(P('508,572c 546,572c 540,592 538,612 541,630c 526,637 511,630c 516,612 514,592'), '#C8344F', C['line'], IN):
        fill(P('506,612c 548,592c 548,604c 506,624c'), '#F2C75C')
        fill(P('530,570 548,570 544,632 532,632 534,600'), '#7E1B38', .4)
    for k, d in enumerate(('475,516c 456,520 436,530 420,536c 424,566 440,592 470,618c 486,598 506,582 527,571c 502,560 482,544 475,529c',
                           '588,513c 604,518 622,524 635,534c 634,562 616,588 584,614c 570,596 550,582 527,571c 552,560 576,544 588,527c')):
        with shape(P(d), W_, C['line'], 4.2):
            fill(P(('410,500c 420,545 444,534 466,526 480,540 500,522c', '560,500 578,524 592,534 602,524 630,540 650,540 650,500')[k]), S_, .95)


def suit_cuffs(side):
    """袖口から覗く、ワイシャツの白い帯と、飾りボタン。"""
    def left():
        a.sleeve_left()
        with shape(P('259,1074 268,1088 292,1106 322,1118 346,1121 369,1116c 374,1102c 346,1106 318,1102 290,1088 266,1064c'), '#FCFBFF', C['line'], IN):
            pass
        for x, y in ((350, 1082), (336, 1080)):
            fill(ellipse(x, y, 5, 5), '#C9CFE8')

    def right():
        a.forearm()
        with shape(P('549,752c 543,768 538,790 533,830 534,858 538,873c 551,877c 548,840 551,796 562,754c'), '#FCFBFF', C['line'], IN):
            pass
        for x, y in ((574, 852), (575, 838)):
            fill(ellipse(x, y, 5, 5), '#C9CFE8')
    return left if side == 'left' else right


def suit_pants():
    """折り目のついたズボン。"""
    a.pants()
    line('452,1100 456,1240 452,1400 440,1520 438,1640', 3.4, .1, .3, op=.8)
    line('628,1100 636,1240 652,1400 676,1520 684,1640', 3.4, .1, .3, op=.8)


# ---------------------------------------------------------------- 一覧
# 30 は素の絵のまま（着せ替えのメニューに出すためだけの番号）
OUTFITS = {
    30: dict(name='水色'),
    31: dict(name='桃色の水玉', weave=dots('#FFFFFF'),
             palette=dict(cloth='#FBC3D8', cloth_shade='#E9A0C4', collar='#FFF0F5', collar_shade='#F0C3DA', button='#FFFFFF')),
    32: dict(name='若草のストライプ', weave=stripes(44, (0, 14, '#9CCFA6'), (27, 4, '#B9DDBB')),
             palette=dict(cloth='#EFF7E8', cloth_shade='#C6DCC8', collar='#FBFDF4', collar_shade='#CFE2CC', button='#FFF6D8', button_shade='#E6D3A2')),
    33: dict(name='チェック', weave=check('#C98F6B', '#8C5A4A'),
             palette=dict(cloth='#FBEFD9', cloth_shade='#E0C7B4', collar='#FFF9EC', collar_shade='#E6D0B8', button='#A9694F', button_shade='#87493B')),
    34: dict(name='夜空', weave=night,
             palette=dict(cloth='#4C5698', cloth_shade='#363B78', collar='#6A74B8', collar_shade='#4A5196', button='#FFE08A', button_shade='#E0B050')),
    # ここから下は、ネタ
    35: dict(name='囚人服', weave=jail, swap={'buttons': jail_buttons},
             palette=dict(cloth='#F7F5F8', cloth_shade='#C9C4D6', collar='#F7F5F8', collar_shade='#C9C4D6', lace='#6A6478', lace_shade='#4A4656', button='#8B869A', button_shade='#68637A')),
    36: dict(name='スーツ柄', weave=pinstripe,
             swap={'buttons': suit_front, 'collar': suit_collar, 'sleeve-left': suit_cuffs('left'), 'forearm': suit_cuffs('right'), 'pants': suit_pants},
             palette=dict(cloth='#59618A', cloth_shade='#424870')),
}


def draw(n, hide=(), swap=None):
    """番号 n のパジャマを着た立ち絵。hide と swap は ato5.draw と同じ（swap に faces.swaps を渡せる）。"""
    k = OUTFITS[n]
    return a.draw(hide=hide, swap={**(swap or {}), **k.get('swap', {})}, palette=k.get('palette'), weave=k.get('weave'))


def sheet(path):
    """全部を半分の大きさで並べる。右端は、ナイトキャップを外した姿。"""
    from PIL import Image
    import tempfile
    jobs = [draw(n) for n in OUTFITS] + [draw(30, hide=['cap'])]
    with tempfile.TemporaryDirectory() as t:
        ps = [os.path.join(t, f'{i}.png') for i in range(len(jobs))]
        render(zip(jobs, ps))
        s = Image.new('RGB', (W // 2 * 4, H // 2 * 2), '#FFFFFF')
        for i, p in enumerate(ps):
            im = Image.open(p).resize((W // 2, H // 2), Image.LANCZOS)
            s.paste(im, (i % 4 * (W // 2), i // 4 * (H // 2)), im)
    s.save(path)


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    ns = [int(x) for x in sys.argv[1:] if x.isdigit()]
    if ns:
        render([(draw(n, hide=['cap'] if '--bare' in sys.argv else ()), os.path.join(here, f'{n}.png')) for n in ns])
    else:
        sheet(os.path.join(here, 'outfits.png'))
