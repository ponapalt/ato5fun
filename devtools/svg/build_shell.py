"""SVG の立ち絵から、シェルの画像（shell/master/）を作る。

python devtools/svg/build_shell.py

作るもの:
  surface0.png        素の立ち絵（231x460）
  face<N>.png         表情の部品。surface0 と違う画素だけ。左上は surface0 の左上（surfaces.txt の element で 0,0 に重ねる）
  surface101.png      瞬き（目だけ）。surface0 の BLINK の位置に重ねる
  surface102.png      口パク（口だけ）。surface0 の TALK の位置に重ねる
部品を surface0 に重ねても、その表情を丸ごと描いた絵と同じにならないときは、何も書き出さずに止まる。
surfaces.txt は書き換えない（BLINK と TALK は、surface.append0 の animation の座標と合わせる）。
"""
import io
import os
import tempfile

import numpy as np
from PIL import Image

import ato5
import faces
from pen import W, H, render

SHELL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shell', 'master')
BLINK, TALK = (84, 75), (106, 103)
NOISE = 3  # 表情の部品に採らない、ごく小さい差
FACE = (75, 50, 175, 130)  # 表情で変わってよい範囲（左、上、右、下）
JITTER = 10  # この範囲の外の、ブラウザの描画の揺らぎとみなす差（アルファを掛けた値）


def shrink(path):
    """1/4 に縮める。透明な画素の色が縁に混ざらないよう、アルファを掛けてから平均する。"""
    a = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    a[..., :3] *= a[..., 3:] / 255
    a = a.reshape(H // 4, 4, W // 4, 4, 4).mean((1, 3))
    a[..., :3] /= np.maximum(a[..., 3:], 1e-6) / 255
    a = np.rint(a).clip(0, 255).astype(np.uint8)
    a[a[..., 3] == 0] = 0
    return a


def part(n, base, img):
    """base と違う画素だけを残した部品。FACE の外は、描画の揺らぎだけのはずなので捨てる。"""
    x0, y0, x1, y1 = FACE
    out = np.ones(base.shape[:2], bool)
    out[y0:y1, x0:x1] = False
    flat = lambda a: a * np.concatenate([a[..., 3:] / 255.] * 3 + [np.ones_like(a[..., 3:])], 2)
    if np.abs(flat(base) - flat(img)).max(2)[out].max() > JITTER:
        raise SystemExit(f'{n}: 顔の範囲（FACE）の外にも違いがある')
    d = (np.abs(base.astype(int) - img).max(2) > NOISE) & ~out
    if (img[d][:, 3] < 255).any():
        raise SystemExit(f'{n}: 表情の違いが、半透明の画素に掛かっている（重ねても同じ絵にならない）')
    return np.where(d[..., None], img, 0).astype(np.uint8)


def save(a, name):
    b = io.BytesIO()
    Image.fromarray(a).save(b, 'PNG', optimize=True)
    with open(os.path.join(SHELL, name), 'wb') as fp:
        fp.write(b.getvalue())


def main():
    ns = [*faces.FACES, *faces.PARTS]
    with tempfile.TemporaryDirectory() as t:
        jobs = [(ato5.draw(swap=faces.swaps(n)), os.path.join(t, f'{n}.png')) for n in ns]
        render(jobs)
        img = {n: shrink(p) for n, (_, p) in zip(ns, jobs)}
    base = img[0]
    files = {'surface0.png': base}  # 全部を確かめてから、まとめて書き出す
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
        print(n, (x0, y0, x1, y1))
    for name, a in files.items():
        save(a, name)


if __name__ == '__main__':
    main()
