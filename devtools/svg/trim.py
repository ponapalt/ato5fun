"""レース、宝石、リボン、房、刺繍など、正装（dress.py）と布団（futon.py）で使う飾りを描く道具。

色は、使う側の COLORS の名前（lace、lace_shade、lace_line、gold など）で選ぶ。
"""
import math
import random
import ato5 as a
from pen import *

C = a.C


def pts(s):
    return P(s) if isinstance(s, str) else s


def arc(p, n):
    """曲線を、長さで n 等分した点の列（n + 1 個）にする。"""
    s = sample(p, k=16)
    ds = [0]
    for q, r in zip(s, s[1:]):
        ds.append(ds[-1] + math.hypot(r[0] - q[0], r[1] - q[1]))
    r, j = [], 0
    for i in range(n + 1):
        v = ds[-1] * i / n
        while j < len(ds) - 2 and ds[j + 1] < v:
            j += 1
        u = (v - ds[j]) / ((ds[j + 1] - ds[j]) or 1)
        r.append((s[j][0] + (s[j + 1][0] - s[j][0]) * u, s[j][1] + (s[j + 1][1] - s[j][1]) * u))
    return r


def length(p):
    s = sample(p, k=16)
    return sum(math.hypot(r[0] - q[0], r[1] - q[1]) for q, r in zip(s, s[1:]))


def mix(p, q, t):
    return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t


def away(A, B):
    """B を逆にたどって付けるこぶを、A と反対へふくらませるための符号。"""
    u, v = arc(A, 2)[1], arc(B, 8)
    d = (v[4][0] - u[0]) * -(v[5][1] - v[3][1]) + (v[4][1] - u[1]) * (v[5][0] - v[3][0])
    return 1 if d > 0 else -1


def lace(top, low, pitch=26, amp=5, thread=True, w=2.4, net=True):
    """帯のレース。top は縫い付ける側、low はこぶの並ぶ側の線で、同じ向きに書く。thread はリボン通しの点線。"""
    A, B = pts(top), pts(low)
    n = max(2, round(length(B) / pitch))
    edge = scallop(B[::-1], n, amp * away(A, B), False, seed=len(B))
    body = [p + ('c',) for p in arc(A, 40)] + edge
    with shape(body, C['lace']):
        U, V = arc(A, n * 4), arc(B, n * 4)
        fill([p + ('c',) for p in U] + [mix(p, q, .4) + ('c',) for p, q in zip(U, V)][::-1], C['lace_shade'], .5)
        if net:
            for i in range(n):
                # こぶごとの、扇形の透かし
                k = i * 4
                fan = [mix(U[k + j], V[k + j], t) for j, t in ((0, .8), (1, .52), (2, .44), (3, .52), (4, .8))]
                stroke(fan, C['lace_shade'], 2.6)
                for j, t in ((0, .98), (1, .74), (1, .94), (2, .62), (2, .82), (2, 1), (3, .74), (3, .94)):
                    fill(ellipse(*mix(U[k + j], V[k + j], t), 2.3, 2), C['lace_shade'])
        if thread:
            m = max(3, round(length(A) / 13))
            T, S = arc(A, m * 2), arc(B, m * 2)
            for i in range(m):
                stroke([mix(T[2 * i], S[2 * i], .2), mix(T[2 * i + 1], S[2 * i + 1], .2)], C['thread'], 3, op=.8)
    stroke([tuple(A[-1][:2]) + ('c',)] + edge + [tuple(A[0][:2]) + ('c',)], C['lace_line'], w)
    # 縫い目の、小さなこぶ
    m = max(3, round(length(A) / 8))
    for q in arc(A, m):
        fill(ellipse(*q, 3.4, 3.2), C['lace'])


def lacework(x0, y0, x1, y1, step=15, seed=1, w=1.7, op=.6):
    """総レースの地。小さな花びらのような輪を敷きつめる。いまの切り抜き（shape の中）に描く。"""
    r = random.Random(seed)
    s = ''
    y, row = y0, 0
    while y < y1:
        x = x0 + (row % 2) * step / 2
        while x < x1:
            cx, cy, t = x + r.uniform(-2, 2), y + r.uniform(-2, 2), r.uniform(0, 6.28)
            k = step * r.uniform(.3, .42)
            q = [(cx + k * math.cos(t + v), cy + k * math.sin(t + v) * .85) for v in (0, 1.1, 2.2, 3.2 + r.uniform(0, 1.6))]
            s += sp(q, False)
            x += step
        y += step * .8
        row += 1
    stroke(s, C['lace_shade'], w, op=op)


def jewel(x, y, rx, ry, deg=0, stone='gem', pearls=14, rim=1.0):
    """真珠で縁取った宝石。rx, ry は石の大きさ。"""
    t0 = math.radians(deg)
    ro, po = rx + 5.2 * rim, ry + 5.2 * rim
    ps = []
    for i in range(pearls):
        t = i / pearls * 2 * math.pi
        u, v = ro * math.cos(t), po * math.sin(t)
        ps.append((x + u * math.cos(t0) - v * math.sin(t0), y + u * math.sin(t0) + v * math.cos(t0)))
    r = 3.6 * rim
    for px, py in ps:
        fill(ellipse(px, py, r + 1.7, r + 1.7), C['pearl_line'])
    fill(ellipse(x, y, ro, po, deg), C['pearl_line'])
    for px, py in ps:
        fill(ellipse(px, py, r, r), C['pearl'])
    fill(ellipse(x, y, rx + 3.6 * rim, ry + 3.6 * rim, deg), C['pearl_shade'])
    with shape(ellipse(x, y, rx, ry, deg), C[stone], C['pearl_line'], 2.2):
        fill(ellipse(x + rx * .25, y + ry * .45, rx * .7, ry * .5, deg), C[stone + '_lite'], .75)
        fill(ellipse(x, y - ry * .1, rx * .55, ry * .5, deg), C[stone + '_dark'], .5, 1)
        fill(ellipse(x - rx * .32, y - ry * .42, rx * .3, ry * .24, deg), '#FFFFFF', .95)


def cloth(s, col='ribbon', shades=(), folds=(), line='line', w=4, fold='line'):
    """布の一片。shades は (形, 色の名前[, 濃さ[, ぼかし]])、folds はしわの線。"""
    with shape(pts(s), C[col], line and C[line], w):
        for z, k, *r in shades:
            fill(P(z), C[k], *(r or (1,)))
        for z in folds:
            ink(P(z), C[fold], 2.5, .15, .6, .75)


def leaf(q, u, v, r, l, wd, col, op=1):
    """葉を 1 枚。q は座標を画布へ移す関数、r は真上からの傾き、l は長さ、wd は幅の半分。"""
    t = math.radians(r)
    dx, dy = math.sin(t), -math.cos(t)
    fill([q(u, v) + ('c',), q(u + dx * l * .55 - dy * wd, v + dy * l * .55 + dx * wd), q(u + dx * l, v + dy * l) + ('c',), q(u + dx * l * .55 + dy * wd, v + dy * l * .55 - dx * wd)], col, op)


def motif(x, y, s=1.0, col='white', op=.95, deg=0):
    """植物の刺繍。中央の穂と、左右に広がる葉。x, y は根元の中央、s は大きさ。"""
    c, n = math.cos(math.radians(deg)) * s, math.sin(math.radians(deg)) * s
    q = lambda u, v: (x + u * c - v * n, y + u * n + v * c)
    ink([q(0, 8), q(0, -20), q(0, -44)], C[col], 4 * s, 0, .4, op)
    leaf(q, 0, -38, 0, 22, 5, C[col], op)
    for d in (-1, 1):
        for v, r, l, w in ((-34, 36, 17, 4), (-20, 50, 24, 4.6)):
            leaf(q, 0, v, d * r, l, w, C[col], op)
        # 外へ巻く枝と、その葉
        ink([q(0, -2), q(d * 12, -8), q(d * 24, -8), q(d * 31, -16), q(d * 28, -25), q(d * 21, -23)], C[col], 4 * s, .1, .3, op)
        leaf(q, d * 14, -8, d * 24, 13, 3.4, C[col], op)
        leaf(q, d * 25, -8, d * 100, 14, 3.4, C[col], op)
        leaf(q, 0, 4, d * 104, 20, 3.4, C[col], op)
        for u, v in ((11, -50), (21, -37), (21, -23)):
            fill(ellipse(*q(d * u, v), 3 * s, 3 * s), C[col], op)


def garland(s, n, col='white', w=2.6, op=.9):
    """裾のレースの上を走る、二重の波形の刺繍。"""
    q = arc(pts(s), n * 4)
    for k, h in ((0, 7), (5, 5)):
        stroke([(x, y + k + (0, h * .7, h, h * .7)[i % 4]) for i, (x, y) in enumerate(q)], C[col], w, op=op)
    for i, (x, y) in enumerate(q):
        fill(ellipse(x, y + (3, 0, 1, 0)[i % 4], *((5, 5) if i % 4 == 0 else (2.8, 2.8))), C[col], op)


def glow(p, col, w, op=1, blur=6):
    """ふちのぼけた線。布のふくらみの、光と影に使う。"""
    fill(P('0,0 1,0 1,1'), C[col], 0, blur)  # ぼかしの定義だけを借りる
    out.pop()
    emit(f'<path d="{sp(pts(p), False)}" fill="none" stroke="{C[col]}" stroke-width="{w}" stroke-linecap="round" opacity="{op}" style="filter:blur({blur}px)"/>')


def seam(p, w=4):
    """キルトの縫い目。くぼみの影と、下の面の照りを添える。"""
    q = pts(p)
    glow(q, 'quilt_deep', 30, .5, 8)
    glow([(x + 5, y + 12, *r) for x, y, *r in q], 'quilt_lite', 9, .8, 3.5)
    glow([(x + 8, y + 22, *r) for x, y, *r in q], 'quilt_lite', 14, .22, 6)
    ink(q, C['line'], w, .06, .06)


def frill(base, outer, lobes=8, amp=13, marks=True, col='lace'):
    """綿の、大きくふくらんだフリル。base は縫い付ける側、outer は外側の線で、同じ向きに書く。"""
    A, B = pts(base), pts(outer)
    k = away(A, B)
    big = scallop(B[::-1], lobes, amp * k, False, seed=lobes)
    small = scallop(big, max(4, round(length(big) / 11)), 1.7 * k, False, seed=2)
    with shape([p + ('c',) for p in arc(A, 40)] + small, C[col], C['line'], 3):
        U, V = arc(A, lobes * 4), arc(B, lobes * 4)
        fill([p + ('c',) for p in U] + [mix(p, q, .3) + ('c',) for p, q in zip(U, V)][::-1], C['lace_shade'], .7, 3)
        for i in range(lobes):
            j = i * 4
            # こぶの谷へ集まるひだと、こぶの丸みの影
            fill([U[j] + ('c',), mix(U[j], V[j + 1], .5), V[j] + ('c',), mix(U[j], V[max(0, j - 1)], .5)], C['lace_shade'], .95, 1)
            fill([mix(U[j + 1], V[j + 1], .1) + ('c',), mix(U[j + 1], V[j + 2], .34), mix(U[j + 1], V[j + 1], .56) + ('c',), mix(U[j + 1], V[j], .34)], C['lace_shade'], .7)
            fill([mix(U[j + 3], V[j + 3], .1) + ('c',), mix(U[j + 3], V[j + 4], .3), mix(U[j + 3], V[j + 3], .48) + ('c',), mix(U[j + 3], V[j + 2], .3)], C['lace_shade'], .7)
            if marks:
                x, y = mix(U[j + 2], V[j + 2], .66)
                for u, v in ((-4, 0), (4, -1), (0, -5), (1, 4)):
                    fill(ellipse(x + u, y + v, 2.2, 1.9), C['eyelet'], .9)
                for t in (1, 3):
                    fill(ellipse(*mix(U[j + t], V[j + t], .5), 1.8, 1.6), C['eyelet'], .7)


def rope(p, w=26, double=False, pitch=0):
    """金の撚り紐。double は、2 本を並べて編んだもの。撚りの 1 目ずつを、葉の形の束として重ねる。"""
    q = pts(p)
    d = sp(q, False)
    emit(f'<path d="{d}" fill="none" stroke="{C["gold_line"]}" stroke-width="{w + 2}"/>')
    h = w / 2
    n = round(length(q) / (pitch or w * .4))
    s = arc(q, n)
    strands = []
    for i in range(n + 1):
        x, y = s[i]
        u, v = s[max(0, i - 1)], s[min(n, i + 1)]
        g = math.hypot(v[0] - u[0], v[1] - u[1]) or 1
        tx, ty = (v[0] - u[0]) / g, (v[1] - u[1]) / g
        at = lambda a_, b: (x + tx * a_ - ty * b, y + ty * a_ + tx * b)
        r = w * .4
        for k in ((-1, 1) if double else (1,)):
            if double:
                z = [at(-r * .9, 0) + ('c',), at(-r * .5, k * h * .55), at(r * .7, k * h * 1.02), at(r * 1.5, k * h * .82), at(r * 1.1, k * h * .4), at(r * .5, 0) + ('c',)]
                l, m = [at(-r * .2, k * h * .22), at(r * .3, k * h * .55), at(r * 1, k * h * .82)], [at(r * .3, k * h * .16), at(r * .9, k * h * .5), at(r * 1.3, k * h * .76)]
            else:
                z = [at(-r * 1.3, -h * .86), at(-r * .6, -h * 1.03), at(r * .3, -h * .3), at(r * 1.2, h * .8), at(r * .6, h * 1.03), at(-r * .4, h * .3)]
                l, m = [at(-r * .7, -h * .7), at(-r * .1, 0), at(r * .6, h * .7)], [at(-r * .4, -h * .7), at(r * .3, 0), at(r * .9, h * .6)]
            strands.append((z, l, m))
    stroke(' '.join(sp(z) for z, _, _ in strands), C['gold_line'], 6)
    for z, l, m in strands:
        fill(z, C['gold'])
        stroke(z, C['gold_shade'], 2, True)
        ink(l, C['gold_lite'], w * .13, .3, .3)
        ink(m, C['gold_shade'], w * .06, .3, .3, .8)
    if double:
        stroke(q, C['gold_line'], 1.8, op=.55)


def bead(x, y, r):
    with shape(ellipse(x, y, r, r), C['gold'], C['gold_line'], 3):
        fill(ellipse(x + r * .3, y + r * .5, r, r * .7), C['gold_shade'], .55, 2)
        fill(ellipse(x - r * .3, y - r * .35, r * .42, r * .36), C['gold_lite'], 1, 1)


def threads(top, low, n, seed=0):
    """房の糸。top と low のあいだを埋める。"""
    U, V = arc(pts(top), n), arc(pts(low), n)
    for i in range(n + 1):
        k = math.sin(i * 2.1 + seed)
        if i % 2:
            ink([U[i], mix(U[i], V[i], .5), mix(U[i], V[i], .97)], C['gold_shade'], 3.2 + k, .1, .3, .9)
        else:
            ink([mix(U[i], V[i], .12), mix(U[i], V[i], .5), mix(U[i], V[i], .9)], C['gold_lite'], 4 + k, .3, .3, .9)


def tassel(beads, collar, left, right, on=None):
    """金の房飾り。beads は (x, y, 半径) の列、collar は (x, y, 幅の半分)、left と right は裾の両端。

    on（閉じた輪郭）を渡すと、その面の上にだけ影を落とす。
    """
    x, y, h = collar
    if on:
        with shape(on, 'none'):
            fill([(x - h, y), (left[0] - 6, left[1] + 6), ((left[0] + right[0]) / 2 + 3, max(left[1], right[1]) + 18), (right[0] + 10, right[1] + 6), (x + h, y)], C['quilt_deep'], .6, 5)
    m = ((left[0] + right[0]) / 2, max(left[1], right[1]) + 7)
    low = [left, ((left[0] + m[0]) / 2, m[1] - 2), m, ((right[0] + m[0]) / 2, m[1] - 2), right]
    d = [(x - h * .8, y + 6, 'c'), (x - h * 1.5, y + 24), ((left[0] * 2 + x - h) / 3, (left[1] * 2 + y) / 3), left + ('c',)] + low[1:4] + [right + ('c',), ((right[0] * 2 + x + h) / 3, (right[1] * 2 + y) / 3), (x + h * 1.5, y + 24), (x + h * .8, y + 6, 'c')]
    with shape(d, C['gold'], C['gold_line'], 3.4):
        threads([(x - h * .8, y + 4), (x, y + 6), (x + h * .8, y + 4)], low, 13)
        fill([(left[0] - 5, left[1] - 12)] + [(p[0], p[1] - 8) for p in low[1:4]] + [(right[0] + 5, right[1] - 12), (right[0], right[1] + 30), (left[0], left[1] + 30)], C['gold_shade'], .3, 3)
    with shape([(x - h, y - 7), (x, y - 9), (x + h, y - 7), (x + h + 1, y + 6), (x, y + 10), (x - h - 1, y + 6)], C['gold'], C['gold_line'], 3):
        stroke([(x - h, y), (x, y + 2), (x + h, y)], C['gold_shade'], 2.4)
    for b in beads:
        bead(*b)


def lobe(q, u, v, r, l, wd, col, op=1):
    """先の丸い葉を 1 枚。leaf と同じ使い方で、先が尖らない。"""
    t = math.radians(r)
    dx, dy = math.sin(t), -math.cos(t)
    at = lambda k, h: q(u + dx * l * k - dy * wd * h, v + dy * l * k + dx * wd * h)
    fill([at(0, 0) + ('c',), at(.4, .55), at(.74, 1), at(1, .3), at(1, -.3), at(.74, -1), at(.4, -.55)], col, op)


def trefoil(q, u, v, r, l, col, op=1):
    """三つに分かれた、丸みのある小さな葉。"""
    for t, k in ((0, 1), (-58, .7), (58, .7)):
        lobe(q, u, v, r + t, l * k, l * .2, col, op)


def damask(x, y, s=1.0, deg=0, col='damask'):
    """唐草の織り柄。中央の茎から、丸い三つ葉と大きな渦が左右に伸びる。x, y は根元、高さは s = 1 でおよそ 110。"""
    c, n = math.cos(math.radians(deg)) * s, math.sin(math.radians(deg)) * s
    q = lambda u, v: (x + u * c - v * n, y + u * n + v * c)
    k = C[col]
    ink([q(0, 2), q(0, -50), q(0, -92)], k, 4.4 * s, .3, .4)
    trefoil(q, 0, -88, 0, 23, k)
    lobe(q, 0, -4, 180, 18, 3.8, k)
    for d in (-1, 1):
        # 上の葉。茎から弓なりに出る
        for v, u, w, l in ((-68, 9, -78, 12), (-46, 13, -60, 15)):
            ink([q(0, v), q(d * u * .6, v - 3), q(d * u, w)], k, 3.6 * s, 0, .2)
            trefoil(q, d * u, w + 2, d * 38, l, k)
        # 渦と、その外側の葉
        ink([q(0, -16), q(d * 8, -36), q(d * 22, -50), q(d * 38, -50), q(d * 47, -38), q(d * 43, -26), q(d * 33, -24), q(d * 29, -31)], k, 6.4 * s, .35, .15)
        fill(ellipse(*q(d * 31, -31), 4.6 * s, 4.6 * s), k)
        for u, v, r, l in ((17, -45, -8, 12), (31, -51, 22, 13), (44, -45, 56, 13), (47, -34, 98, 11), (40, -24, 150, 10)):
            trefoil(q, d * u, v, d * r, l, k)
        lobe(q, d * 25, -49, d * 160, 13, 3, k)
        # 根元の、上向きの小枝
        ink([q(0, 0), q(d * 10, -2), q(d * 20, -9), q(d * 24, -17)], k, 4.4 * s, .1, .2)
        trefoil(q, d * 23, -14, d * 14, 13, k)
        lobe(q, d * 14, -5, d * 118, 14, 3.4, k)
        lobe(q, d * 8, -2, d * 24, 12, 3, k)
