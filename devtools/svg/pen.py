"""手描き用の小さな画材箱。曲線、強弱のある線、影つきの面を SVG の要素にする。

座標は、シェルの画像の 4 倍（924x1840）の画布で書く。点の並びは P('x,y x,y ...') と書き、
後ろに c を付けた点は角、付けない点はなめらかな通過点になる。
"""
import math

W, H = 924, 1840
out = []
defs = []
_n = [0]


def restart():
    out.clear()
    defs.clear()
    _n[0] = 0


def nid(p):
    _n[0] += 1
    return f'{p}{_n[0]}'


def emit(s):
    out.append(s)


def f(v):
    return f'{v:.1f}'.replace('-0.0', '0.0')


def P(s):
    r = []
    for t in s.split():
        x, y = t.rstrip('c').split(',')
        r.append((float(x), float(y)) + (('c',) if t.endswith('c') else ()))
    return r


def segs(pts, closed=False):
    """通過点の列を 3 次ベジェの列にする。3 番目の要素が 'c' の点は角。"""
    n = len(pts)

    def tan(i):
        p = pts[i]
        if len(p) > 2 or (not closed and i in (0, n - 1)):
            return None
        a, b = pts[(i - 1) % n], pts[(i + 1) % n]
        # 前後の点までの距離で重みを付ける。間隔の違う点が並んでも、線がうねらない
        da = math.hypot(p[0] - a[0], p[1] - a[1]) or 1
        db = math.hypot(b[0] - p[0], b[1] - p[1]) or 1
        dx = (p[0] - a[0]) / da * db + (b[0] - p[0]) / db * da
        dy = (p[1] - a[1]) / da * db + (b[1] - p[1]) / db * da
        d = math.hypot(dx, dy) or 1
        return dx / d, dy / d
    r = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        p, q = pts[i], pts[j]
        l = math.hypot(q[0] - p[0], q[1] - p[1]) * .35
        t, u = tan(i), tan(j)
        c1 = (p[0] + t[0] * l, p[1] + t[1] * l) if t else None
        c2 = (q[0] - u[0] * l, q[1] - u[1] * l) if u else None
        if c1 is None:
            g = c2 or q
            c1 = (p[0] + (g[0] - p[0]) * .4, p[1] + (g[1] - p[1]) * .4)
        if c2 is None:
            c2 = (q[0] + (c1[0] - q[0]) * .4, q[1] + (c1[1] - q[1]) * .4)
        r.append((p[:2], c1, c2, q[:2]))
    return r


def sp(pts, closed=True):
    s = segs(pts, closed)
    d = f'M{f(s[0][0][0])} {f(s[0][0][1])}'
    for _, a, b, q in s:
        d += f'C{f(a[0])} {f(a[1])} {f(b[0])} {f(b[1])} {f(q[0])} {f(q[1])}'
    return d + ('Z' if closed else '')


def sample(pts, closed=False, k=7):
    r, sg = [], segs(pts, closed)
    for p, a, b, q in sg:
        for i in range(k):
            t = i / k
            m = 1 - t
            r.append(tuple(m**3 * p[c] + 3 * m * m * t * a[c] + 3 * m * t * t * b[c] + t**3 * q[c] for c in (0, 1)))
    if not closed:
        r.append(tuple(sg[-1][3]))
    return r


def poly(pts):
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts) + 'Z'


def fill(pts, col, op=1, blur=0):
    """線のない面。pts は点の列か、path の d。blur はふちのぼかし。"""
    d = pts if isinstance(pts, str) else sp(pts)
    x = f' opacity="{op}"' if op < 1 else ''
    if blur:
        i = f'blur{str(blur).replace(".", "_")}'
        t = f'<filter id="{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{blur}"/></filter>'
        if t not in defs:
            defs.append(t)
        x += f' filter="url(#{i})"'
    emit(f'<path d="{d}" fill="{col}"{x}/>')


def ink(pts, col, w=3.2, a=.3, b=.3, op=1, k=7):
    """入りと抜きのある線。a, b は細くなる区間の割合（0 なら太いまま）。k は曲線の細かさ。"""
    s = sample(pts, k=k)
    ds = [0]
    for p, q in zip(s, s[1:]):
        ds.append(ds[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    n = len(s) - 1
    L, R = [], []
    for i, (x, y) in enumerate(s):
        p, q = s[max(0, i - 1)], s[min(n, i + 1)]
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = math.hypot(dx, dy) or 1
        t = ds[i] / (ds[-1] or 1)
        u = min(1, t / a if a else 1, (1 - t) / b if b else 1)
        h = w / 2 * (.14 + .86 * math.sin(u * math.pi / 2))
        L.append((x - dy / d * h, y + dx / d * h))
        R.append((x + dy / d * h, y - dx / d * h))
    o = f' opacity="{op}"' if op < 1 else ''
    emit(f'<path d="{poly(L + R[::-1])}" fill="{col}"{o}/>')


def stroke(pts, col, w, closed=False, op=1):
    """太さの変わらない線。"""
    o = f' opacity="{op}"' if op < 1 else ''
    d = pts if isinstance(pts, str) else sp(pts, closed)
    emit(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{o}/>')


def sharpen(pts, limit=105):
    """曲がりのきつい点を角にする。影の先を、丸めずに尖らせる。"""
    n, r = len(pts), []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        t = math.degrees(math.atan2(b[1] - p[1], b[0] - p[0]) - math.atan2(p[1] - a[1], p[0] - a[0]))
        r.append(p if len(p) > 2 or abs((t + 180) % 360 - 180) < limit else p + ('c',))
    return r


def contour(pts, col, w, tip=.3, reach=46):
    """閉じた輪郭を角で切り分け、角へ向けて細く抜いた線で縁取る。毛先が尖って見える。"""
    k = [i for i, p in enumerate(pts) if len(p) > 2]
    if not k:
        return stroke(pts, col, w, True)
    for a, b in zip(k, k[1:] + [k[0] + len(pts)]):
        run = [pts[i % len(pts)] for i in range(a, b + 1)]
        s = sample(run)
        ds = [0]
        for p, q in zip(s, s[1:]):
            ds.append(ds[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        r = min(reach, ds[-1] * .4) or 1
        L, R = [], []
        for i, (x, y) in enumerate(s):
            p, q = s[max(0, i - 1)], s[min(len(s) - 1, i + 1)]
            dx, dy = q[0] - p[0], q[1] - p[1]
            d = math.hypot(dx, dy) or 1
            t = min(1, ds[i] / r, (ds[-1] - ds[i]) / r)
            h = w / 2 * (tip + (1 - tip) * math.sin(t * math.pi / 2))
            L.append((x - dy / d * h, y + dx / d * h))
            R.append((x + dy / d * h, y - dx / d * h))
        fill(poly(L + R[::-1]), col)


class shape:
    """面を塗り、with の中の描画をその面で切り抜き、最後に輪郭線を引く。line が無ければ線は引かない。"""

    def __init__(self, pts, col, line=None, w=5):
        self.d = pts if isinstance(pts, str) else sp(pts)
        self.col, self.line, self.w = col, line, w

    def __enter__(self):
        c = nid('c')
        defs.append(f'<clipPath id="{c}"><path d="{self.d}"/></clipPath>')
        fill(self.d, self.col)
        emit(f'<g clip-path="url(#{c})">')
        return self

    def __exit__(self, *_):
        emit('</g>')
        if self.line:
            stroke(self.d, self.line, self.w)

    def plain(self):
        with self:
            pass


def scallop(pts, bumps, amp, closed=True, seed=0):
    """縁を小さなこぶの連なりにした点の列。毛足のあるものや綿に使う。"""
    s = sample(pts, closed, 24)
    if closed:
        s.append(s[0])
    ds = [0]
    for p, q in zip(s, s[1:]):
        ds.append(ds[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    ws = [1 + .38 * math.sin(i * 2.7 + seed) for i in range(bumps)]
    cs, t = [0], sum(ws)
    for w in ws:
        cs.append(cs[-1] + w / t * ds[-1])

    def at(v):
        j = 0
        while j < len(ds) - 2 and ds[j + 1] < v:
            j += 1
        u = (v - ds[j]) / ((ds[j + 1] - ds[j]) or 1)
        p, q = s[j], s[j + 1]
        d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, (q[1] - p[1]) / d, -(q[0] - p[0]) / d)
    r = []
    for i in range(bumps):
        k = amp * (.75 + .5 * ws[i] / 1.38)
        for u in (0, .22, .5, .78):
            x, y, nx, ny = at(cs[i] + (cs[i + 1] - cs[i]) * u)
            h = 0 if u == 0 else k * (1 if u == .5 else .72)
            r.append((x + nx * h, y + ny * h) + (('c',) if u == 0 else ()))
    if not closed:
        r.append(tuple(pts[-1][:2]) + ('c',))
    return r


def ellipse(cx, cy, rx, ry, deg=0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    r = []
    for i in range(12):
        t = i / 12 * 2 * math.pi
        x, y = rx * math.cos(t), ry * math.sin(t)
        r.append((cx + x * c - y * s, cy + x * s + y * c))
    return r


def svg(size=(W, H), top=0):
    """top は、y = 0 より上に空ける高さ。"""
    w, h = size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'width="{w}" height="{h}" viewBox="0 {-top} {w} {h}">'
            f'<defs>{"".join(defs)}</defs>\n' + '\n'.join(out) + '\n</svg>\n')


def render(jobs, scale=1, size=(W, H)):
    """[(SVG の文字列, 書き出す PNG)] を、Chrome で描く。背景は透明。size は画布の大きさ。"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        # GPU で描くと、同じ SVG でも Chrome を起動するたびに画素が変わることがある
        b = p.chromium.launch(channel='chrome', args=['--disable-gpu'])
        g = b.new_page(viewport=dict(width=size[0], height=size[1]), device_scale_factor=scale)
        for s, png in jobs:
            g.set_content('<style>*{margin:0}svg{display:block}</style>' + s)
            g.screenshot(path=png, omit_background=True)
        b.close()
