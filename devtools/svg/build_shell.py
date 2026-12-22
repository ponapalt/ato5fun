"""SVG の立ち絵から、シェルの画像（shell/master/）を作る。

python devtools/svg/build_shell.py [番号...]    番号は 0（表情、瞬き、口パク、ナイトキャップも）、10（11 と、頭の飾りも）、30、40、201（202 と 203 も）、31〜36（パジャマ。outfits.py の番号）。書かなければ全部

作るもの:
  surface0.png        素の立ち絵（231x460）。ナイトキャップはかぶっていない
  cap.png             着せ替えのナイトキャップ（既定で着ける）。surface0 と表情の上に重ねる
  pajama<N>.png       着せ替えのパジャマ（outfits.py の 31 から）。素の絵は水色を着ているので、違う画素だけ
  face<N>.png         表情の部品。surface0 と違う画素を GROW だけ膨張させた範囲（アルファは 0 か 255）。左上は surface0 の左上（surfaces.txt の element で 0,0 に重ねる）
  surface101.png      瞬き（目だけ）。surface0 の BLINK の位置に重ねる
  surface102.png      口パク（口だけ）。surface0 の TALK の位置に重ねる
  surface30.png       正装（dress.py）
  surface40.png       布団（futon.py）
  surface201-203.png  寝顔の頭の上に浮かぶ z（zzz.py。64x64）
  surface10.png       置き時計ゅう（clock.py。117x224。上の 64 は、頭の飾りが飛び出す空間）。頭の飾りはなく、台座だけ
  popup<N>.png        着せ替えの、頭の飾り（popup.py の 40 から）。surface10 の奥に重ねる（interpolate）
  face11.png          置き時計ゅうの、見開いた目。surface10 から、表情の部品と同じように切り抜く
部品を元の絵（surface0、surface10）に重ねても、その表情を丸ごと描いた絵と同じにならないときは、何も書き出さずに止まる。
surfaces.txt は書き換えない（BLINK と TALK は、surface.append0 の animation の座標と合わせる）。
"""
import io
import os
import sys
import tempfile

import numpy as np
from PIL import Image

import ato5
import clock
import dress
import faces
import futon
import outfits
import popup
import zzz
from pen import render

SHELL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shell', 'master')
BLINK, TALK = (84, 75), (106, 103)
NOISE = 3  # 表情の部品に採らない、ごく小さい差
GROW = 3  # 表情の部品の切り抜きを膨張させる幅。素の絵と同じ色の所が虫食いに抜けず、切り抜きを目で確かめやすい
FACE = (75, 50, 175, 130)  # 表情で変わってよい範囲（左、上、右、下）
CLOCK_FACE = (25, 96, 92, 124)  # 置き時計ゅうの、同じ範囲
JITTER = 10  # この範囲の外の、ブラウザの描画の揺らぎとみなす差（アルファを掛けた値）
WEAR = 16  # 着せ替えの部品を重ねたときに許す差。素の絵の、ほぼ不透明な縁（アルファ 254 など）の色は、上から重ねても変えきれない

SEAM = 60  # 奥に重ねる飾りの、境目の画素に許す差。縮めてから重ねるので、縁の混ざり方が少し違う


def shrink(path):
    """1/4 に縮める。透明な画素の色が縁に混ざらないよう、アルファを掛けてから平均する。"""
    a = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    a[..., :3] *= a[..., 3:] / 255
    h, w = a.shape[:2]
    a = a.reshape(h // 4, 4, w // 4, 4, 4).mean((1, 3))
    a[..., :3] /= np.maximum(a[..., 3:], 1e-6) / 255
    a = np.rint(a).clip(0, 255).astype(np.uint8)
    a[a[..., 3] == 0] = 0
    return a


def grow(d, r):
    """マスクを、縦横斜めに r 画素膨張させる。"""
    h, w = d.shape
    p = np.pad(d, r)
    return np.any([p[y:y + h, x:x + w] for y in range(2 * r + 1) for x in range(2 * r + 1)], 0)


def part(n, base, img, face=FACE):
    """base と違う画素を GROW だけ膨張させて切り抜いた部品。アルファは 0 か 255。face の外の違いは、描画の揺らぎだけのはずなので数えない。"""
    x0, y0, x1, y1 = face
    out = np.ones(base.shape[:2], bool)
    out[y0:y1, x0:x1] = False
    flat = lambda a: a * np.concatenate([a[..., 3:] / 255.] * 3 + [np.ones_like(a[..., 3:])], 2)
    if np.abs(flat(base) - flat(img)).max(2)[out].max() > JITTER:
        raise SystemExit(f'{n}: 顔の範囲の外にも違いがある')
    d = (np.abs(base.astype(int) - img).max(2) > NOISE) & ~out
    if (img[d][:, 3] < 255).any():
        raise SystemExit(f'{n}: 表情の違いが、半透明の画素に掛かっている（重ねても同じ絵にならない）')
    d = grow(d, GROW) & (img[..., 3] == 255)
    return np.where(d[..., None], img, 0).astype(np.uint8)


def over(base, top):
    """base に top を重ねた絵（SSP の overlay と同じ）。"""
    b, t = base.astype(float), top.astype(float)
    ta, ba = t[..., 3:] / 255, b[..., 3:] / 255
    a = ta + ba * (1 - ta)
    c = (t[..., :3] * ta + b[..., :3] * ba * (1 - ta)) / np.maximum(a, 1e-6)
    return np.concatenate([c, a * 255], 2)


def gap(a, b):
    """2 枚の絵の、見た目の差のいちばん大きい所（アルファを掛けた値。0〜255）。"""
    f = lambda z: np.concatenate([z[..., :3] * (z[..., 3:] / 255.), z[..., 3:]], 2)
    return np.abs(f(a.astype(float)) - f(b.astype(float))).max()


def wear(n, base, img):
    """base に重ねると img になる、着せ替えの部品。外へ広がる縁は、下の絵の分を差し引いた濃さにする。"""
    b, t = base.astype(float), img.astype(float)
    d = np.abs(b - t).max(2) > NOISE
    ba, ta = b[..., 3:] / 255, t[..., 3:] / 255
    a = np.where(ba < 1, (ta - ba) / np.maximum(1 - ba, 1e-6), 1).clip(0, 1)
    c = (t[..., :3] * ta - b[..., :3] * ba * (1 - a)) / np.maximum(a, 1e-6)
    p = np.rint(np.concatenate([c, a * 255], 2)).clip(0, 255).astype(np.uint8)
    p[~d | (p[..., 3] == 0)] = 0
    g = gap(over(base, p), img)
    if g > WEAR:
        raise SystemExit(f'{n}: 重ねても同じ絵にならない（差 {g:.0f}）。素の絵より小さい所がある')
    return p


def trim(p):
    """右と下の透明な所を切り落とす。"""
    _, _, x1, y1 = Image.fromarray(p).getchannel('A').getbbox()
    return p[:y1, :x1]


def save(a, name):
    b = io.BytesIO()
    Image.fromarray(a).save(b, 'PNG', optimize=True)
    with open(os.path.join(SHELL, name), 'wb') as fp:
        fp.write(b.getvalue())


def shots(jobs, **k):
    """{名前: SVG の文字列} を描いて縮め、{名前: 画像} で返す。"""
    with tempfile.TemporaryDirectory() as t:
        jobs = {n: (d, os.path.join(t, f'{n}.png')) for n, d in jobs.items()}
        render(jobs.values(), **k)
        return {n: shrink(p) for n, (_, p) in jobs.items()}


def girl():
    """素の立ち絵、表情、瞬き、口パク、ナイトキャップ。"""
    ns = [*faces.FACES, *faces.PARTS]
    img = shots({n: ato5.draw(hide=['cap'], swap=faces.swaps(n)) for n in ns})
    capped = shots({n: ato5.draw(swap=faces.swaps(n)) for n in ns})
    base = img[0]
    files = {'surface0.png': base}
    for n in ns[1:]:
        p = part(n, base, img[n])
        x0, y0, x1, y1 = Image.fromarray(p).getchannel('A').getbbox()
        if n in faces.PARTS:
            ox, oy = BLINK if n == 101 else TALK
            if x0 < ox or y0 < oy:
                raise SystemExit(f'{n}: surfaces.txt の座標 {ox},{oy} より左上にはみ出す: {x0},{y0}')
            files[f'surface{n}.png'] = p[oy:y1, ox:x1]
        else:
            files[f'face{n}.png'] = p[:y1, :x1]
    cap = wear('cap', base, capped[0])
    for n in ns:  # 帽子は、どの表情に重ねても合う
        g = gap(over(img[n], cap), capped[n])
        if g > JITTER:
            raise SystemExit(f'cap: 表情 {n} に重ねると合わない（差 {g:.0f}）')
    files['cap.png'] = trim(cap)
    return files


def pajama(n):
    """パジャマ。表情で変わる範囲と、ナイトキャップには掛からない。"""
    img = shots({0: ato5.draw(hide=['cap']), 1: outfits.draw(n, hide=['cap'])})
    p = wear(n, img[0], img[1])
    if p[:FACE[3] - 4, :, 3].any():
        raise SystemExit(f'{n}: 顔の高さまで違いがある')
    return {f'pajama{n}.png': trim(p)}


def clocks():
    """置き時計ゅうと、見開いた目、頭の飾り。"""
    k = dict(size=clock.SIZE)
    img = shots({n: clock.draw(hide=['knob'], swap=k) for n, k in clock.FACES.items()}, **k)
    pop = shots({n: clock.draw(only=['knob'], swap={'knob': f}) for n, (_, f) in popup.POPUPS.items()}, **k)
    whole_ = shots({n: clock.draw(swap={'knob': f}) for n, (_, f) in popup.POPUPS.items()}, **k)
    for n in pop:  # 奥に重ねた絵が、丸ごと描いた絵と合うか
        g = gap(over(pop[n], img[10]), whole_[n])
        print(f'popup{n}: 境目の差 {g:.0f}')
        if g > SEAM:
            raise SystemExit(f'popup{n}: 奥に重ねても同じ絵にならない（差 {g:.0f}）')
    p = part(11, img[10], img[11], CLOCK_FACE)
    x0, y0, x1, y1 = Image.fromarray(p).getchannel('A').getbbox()
    return {'surface10.png': img[10], 'face11.png': p[:y1, :x1], **{f'popup{n}.png': trim(q) for n, q in pop.items()}}


def whole(jobs, **k):
    """ほかの絵と重ねない、1 枚の絵。"""
    return {f'surface{n}.png': p for n, p in shots(jobs, **k).items()}


TARGETS = {
    0: girl,
    10: clocks,
    30: lambda: whole({30: dress.draw()}),
    40: lambda: whole({40: futon.draw()}),
    201: lambda: whole({n: zzz.draw(n) for n in (201, 202, 203)}, size=zzz.SIZE),
    **{n: (lambda n=n: pajama(n)) for n in outfits.OUTFITS if n != 30},
}


def main():
    ns = [int(x) for x in sys.argv[1:]] or list(TARGETS)
    for n in ns:
        if n not in TARGETS:
            raise SystemExit(f'知らない番号: {n}（使えるのは {", ".join(map(str, TARGETS))}）')
    files = {}
    for n in ns:
        files.update(TARGETS[n]())
    for name, a in files.items():  # 全部を確かめてから、まとめて書き出す
        save(a, name)
        print(name, a.shape[1], a.shape[0])


if __name__ == '__main__':
    main()
