"""当たり判定の多角形を作り、shell/master/surfaces.txt の collisionex を書き換える。

python collision.py              書き換える（座標の行だけ。ほかは変えない）
python collision.py --show 出力.png  書き換えたあとの判定を、絵に重ねて見せる

部位ごとに 1 色で塗った絵を SVG から描かせ、見えている形を多角形に起こす。立ち絵の形や部位を変えたら、実行し直す。
表情ではほとんど形が変わらないので、surface0 の判定を全部の表情で使う。
上に書いた判定ほど手前になる。着せ替え（animation）の判定は、サーフェスの判定より手前になる。
"""
import os
import re
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw

import ato5
import clock
import dress
import futon
import popup
from pen import render

SHELL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shell', 'master')
TXT = os.path.join(SHELL, 'surfaces.txt')
HAIR = ('back-hair', 'temples', 'drill-left', 'drill-right', 'crown', 'bangs', 'crown-top', 'ahoge', 'ear')
FACE = ('face', 'hair-shadow', 'cheeks', 'nose', 'mouth', 'eyes')


def dyed(jobs, size):
    """{名前: (SVG, 部位の一覧)} を、部位ごとの塗り分け図にして、{名前: {部位: 見えている形}} で返す。"""
    with tempfile.TemporaryDirectory() as t:
        todo, inks = [], {}
        for n, (s, parts) in jobs.items():
            ids = [p[0] for p in parts]
            inks[n] = {i: ((k * 53 + 20) % 251, (k * 97 + 40) % 241, 255 - k) for k, i in enumerate(ids)}
            f = ''
            for i, c in inks[n].items():
                f += (f'<filter id="flat-{i}" x="-.1" y="-.1" width="1.2" height="1.2" color-interpolation-filters="sRGB">'
                      '<feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="discrete" tableValues="0 1"/></feComponentTransfer>'
                      f'<feFlood flood-color="rgb{c}"/><feComposite in2="a" operator="in"/></filter>')
                s = s.replace(f'<g id="{i}" ', f'<g id="{i}" filter="url(#flat-{i})" ')
            todo.append((s.replace('<defs>', '<defs>' + f, 1), os.path.join(t, f'{n}.png')))
        render(todo, size=size)
        pics = {n: np.asarray(Image.open(p).convert('RGBA')) for n, (_, p) in zip(jobs, todo)}
    return {n: {i: (pics[n] == [*c, 255]).all(-1) for i, c in inks[n].items()} for n in jobs}


def close(m, k):
    p = cv2.copyMakeBorder(m.astype(np.uint8), k, k, k, k, cv2.BORDER_CONSTANT)
    return cv2.morphologyEx(p, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))[k:-k, k:-k].astype(bool)


def polygons(m, eps=.9):
    """4 倍の画布の形を、シェルの座標の多角形にする。穴は塗りつぶす。小さな切れ端は捨てる。"""
    h, w = m.shape
    m = (m.reshape(h // 4, 4, w // 4, 4).mean((1, 3)) >= .5).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    k = 4  # 画素の中心ではなく境目を通るように、拡大してから輪郭を取る
    cs, _ = cv2.findContours(np.kron(m, np.ones((k, k), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return sorted([tuple(int(v) for v in p[0]) for p in np.round((cv2.approxPolyDP(z, eps * k, True) + .5) / k)]
                  for z in cs if cv2.contourArea(z) >= 40 * k * k)


def lines(**shapes):
    """名前と形を、手前から順に、collisionex の中身の行にする。"""
    return [f'{n},polygon,' + ','.join(f'{x},{y}' for x, y in ring) for n, m in shapes.items() for ring in polygons(m)]


def split_head(any_, hair, brow):
    """顔と髪を分ける。目のあいだに垂れる前髪は、顔として扱う（顔の凸包の内側で、眉より下）。"""
    pts = np.argwhere(any_(*FACE))[:, ::-1].astype(np.int32)
    hull = cv2.fillConvexPoly(np.zeros(hair.shape, np.uint8), cv2.convexHull(pts), 1).astype(bool)
    y = np.arange(hair.shape[0])[:, None]
    face = close(any_(*FACE, 'lashes', 'brows') & hull | hull & hair, 15) & (y >= brow)
    return face, close(hair | any_(*FACE), 21) & ~face


def build():
    """{(surfaces.txt の見出し, animation の番号か None): 行}"""
    pick = lambda d: lambda *ids: np.any([d[i] for i in ids if i in d], 0)
    g = dyed({'bare': (ato5.draw(hide=['cap']), ato5.PARTS), 'cap': (ato5.draw(), ato5.PARTS),
              'dress': (dress.draw(), dress.PARTS), 'futon': (futon.draw(), futon.PARTS)}, (ato5.W, ato5.H))
    c = dyed({n: (clock.draw(swap={'knob': f}), clock.PARTS) for n, (_, f) in popup.POPUPS.items()}, clock.SIZE)
    r = {}

    p = pick(g['bare'])
    bust = close(p('neck', 'shirt', 'buttons', 'collar', 'clock', 'hand-clock', 'forearm', 'sleeve-right'), 9)
    face, head = split_head(p, p(*HAIR), 240)
    r['surface0,1,2,3,4,5,6,7,8,9,20,21,22,23,24,25', None] = lines(
        Face=face, Bust=bust & ~head, Head=head, Pillow=close(p('pillow'), 9), Feet=p('slippers'))
    r['surface.append0-9,20-25', 20] = lines(Head=close(g['cap']['cap'], 15))

    p = pick(g['dress'])
    bust = close(p('bust', 'bodice', 'jabot', 'neckline', 'choker', 'gloves'), 9)
    face, head = split_head(p, p(*HAIR, 'tiara', 'head-bow'), 216)
    r['surface30', None] = lines(Face=face, Bust=bust & ~head, Head=head)
    r['surface40', None] = lines(Futon=close(np.any(list(g['futon'].values()), 0), 15))

    p = pick(c[40])
    y = np.arange(clock.SIZE[1])[:, None] - clock.HEAD
    r['surface10,11', None] = lines(ClockFace=close(p('body', 'eyes', 'mouth', 'roof-shadow'), 9) & (y < 300), Dial=close(p('ring', 'ticks', 'hands'), 9), Knob=p('socket'))
    for n in popup.POPUPS:
        r['surface.append10,11', n] = lines(Knob=close(c[n]['knob'], 25))
    return r


def rewrite(hits):
    """見出しごとに、いまの判定の行を、新しい行に置き換える。"""
    s = open(TXT, encoding='utf-8').read()
    for (head, anim), new in hits.items():
        key = 'collision' if anim is None else rf'animation{anim}\.collision'
        done = False
        for m in re.finditer(re.escape('\n' + head + '\n{\n') + r'(.*?)\n}', s, re.S):
            body = m[1].split('\n')
            at = [i for i, x in enumerate(body) if re.match(rf'\s*{key}(ex)?\d+,', x)]
            if anim is not None and not at:  # まだ判定の無い着せ替え。pattern の次に入れる
                at = [i + 1 for i, x in enumerate(body) if re.match(rf'\s*animation{anim}\.pattern\d+,', x)][-1:]
                body[at[0]:at[0]] = [''] if at else []
            if not at:
                continue
            pre = 'collisionex' if anim is None else f'animation{anim}.collisionex'
            keep = [x for i, x in enumerate(body) if i not in at]
            keep[at[0]:at[0]] = [f'\t{pre}{i},{x}' for i, x in enumerate(new)]
            s = s[:m.start(1)] + '\n'.join(keep) + s[m.end(1):]
            done = True
            break
        if not done:
            raise SystemExit(f'surfaces.txt に、{head} の判定を書く所がない（animation {anim}）')
    with open(TXT, 'w', encoding='utf-8', newline='\n') as fp:
        fp.write(s)


def show(hits, path):
    """判定を絵に重ねて並べる。右の 6 つは、頭の飾りごと。"""
    hue = dict(Face='#FF4FA3', Head='#8A5BFF', Bust='#00A2B1', Pillow='#1DB954', Feet='#E53935', Futon='#FF7A00', ClockFace='#FF4FA3', Dial='#2F7BFF', Knob='#E53935')
    keys = list(hits)
    jobs = [(ato5.draw(hide=['cap']), (924, 1840), keys[:1]), (ato5.draw(), (924, 1840), keys[1::-1]), (dress.draw(), (924, 1840), keys[2:3]), (futon.draw(), (924, 1840), keys[3:4])]
    jobs += [(clock.draw(swap={'knob': f}), clock.SIZE, [keys[5 + i], keys[4]]) for i, (_, f) in enumerate(popup.POPUPS.values())]
    o, x = Image.new('RGB', (4 * 462 + 3 * 234, 920), '#E8EEE8'), 0
    with tempfile.TemporaryDirectory() as t:
        for i, (s, size, ks) in enumerate(jobs):
            f = os.path.join(t, f'{i}.png')
            render([(s, f)], size=size)
            im = Image.open(f).convert('RGBA').resize((size[0] // 2, size[1] // 2), Image.LANCZOS)
            lay = Image.new('RGBA', im.size)
            d = ImageDraw.Draw(lay)
            for row in [r for k in ks for r in hits[k]][::-1]:
                n, _, *v = row.split(',')
                q = [(2 * int(a), 2 * int(b)) for a, b in zip(v[::2], v[1::2])]
                d.polygon(q, fill=hue[n] + '70')
                d.line(q + q[:1], fill=hue[n], width=1)
            im.alpha_composite(lay)
            o.paste(im, (i * 462, 0) if i < 4 else (4 * 462 + (i - 4) % 3 * 234, (i - 4) // 3 * 460), im)
    o.save(path)


if __name__ == '__main__':
    hits = build()
    rewrite(hits)
    for (h, n), v in hits.items():
        print(h, '' if n is None else f'animation{n}', len(v), 'polygons', sum(x.count(',') // 2 for x in v), 'points')
    if sys.argv[1:2] == ['--show']:
        show(hits, sys.argv[2])
