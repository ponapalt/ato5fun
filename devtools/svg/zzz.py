"""寝顔（21）の頭の上に浮かぶ z を描く。

画布は 256x256（シェルの 64x64 の 4 倍）。201 = z、202 = zZ、203 = zZz で、大きさの違う Z を、左下から 1 つずつ足す。

python zzz.py    zzz.svg と zzz.png（203 の絵）を描く
"""
import ato5 as a
from pen import *

SIZE = (256, 256)
COLORS = dict(z='#8371D6', halo='#FFFFFF')
C = a.C
# (左, 上, 右, 下, 横線の太さ, 斜線の太さ)
ZS = ((25, 184, 52, 214, 6, 7.5), (83, 108, 123, 156, 7, 11), (155, 23, 205, 84, 8, 14))


def z(x0, y0, x1, y1, t, w):
    """Z を 1 つ。白いふちで、暗い髪の上でも読める。"""
    d = poly([(x0, y0), (x1, y0), (x1, y0 + t), (x0 + w * 1.25, y1 - t), (x1, y1 - t), (x1, y1), (x0, y1), (x0, y1 - t), (x1 - w * 1.25, y0 + t), (x0, y0 + t)])
    stroke(d, C['halo'], 15, op=.45)
    stroke(d, C['halo'], 9)
    fill(d, C['z'])
    stroke(d, C['z'], 1.6)


PARTS = [(f'z{i + 1}', f'{i + 1} つめの Z', lambda k=k: z(*k)) for i, k in enumerate(ZS)]


def draw(n=203, **k):
    """n: シェルの番号（201-203）。ほかは ato5.draw と同じ。"""
    return a.draw(only=[p[0] for p in PARTS[:n - 200]], parts=PARTS, colors=COLORS, size=SIZE, **k)


if __name__ == '__main__':
    a.save('zzz', draw(), SIZE)
