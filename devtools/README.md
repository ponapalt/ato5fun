# 立ち絵（`devtools/svg/`）

シェルのキャラクターの絵は、どれも Python のスクリプトが座標から部位ごとに描く SVG から作ります。画像生成 AI は使いません（形と色は、gpt-image で作った以前の画像から読み取りました。正装と布団の下敷きは `devtools/dress/` と `devtools/futon/` に残してあります）。ダークモード用の暗い層（900、901）だけは `devtools/dark/` が作ります。

このフォルダ（`devtools/`）は開発用です。nar にもネットワーク更新にも入りません（`.narignore`）。

| ファイル | 中身 |
|---|---|
| `pen.py` | 画材箱。なめらかな曲線、入りと抜きのある線、影つきの面、もこもこの縁 |
| `ato5.py` | 素の立ち絵。色（`COLORS`）、部位を描く関数、部位の順番（`PARTS`）、組み立て（`draw`） |
| `faces.py` | 表情。違うのは `FACES` の値（目、まつ毛、眉、口、頬、記号）だけで、髪と服は素の絵と共通 |
| `dress.py` | 正装（surface30）。姿勢も髪型も違うので、部位は `ato5.py` とは別に持つ。縦ロールと目の描き方は `ato5.py` のものを使う |
| `futon.py` | 布団（surface40） |
| `clock.py` | 置き時計ゅう（surface10）と、見開いた目（11）。画布は 468x896。上の 256 は、頭の飾りが飛び出す空間（y が負） |
| `popup.py` / `popup.png` | 着せ替えの、置き時計ゅうの頭の飾り（鳩、国旗など）と、その見本 |
| `collision.py` | 当たり判定の多角形を作り、`shell/master/surfaces.txt` の `collisionex` を書き換える |
| `outfits.py` | 着せ替えのパジャマ（色、柄、ネタの衣装）。番号はシェルの着せ替えの番号と同じ |
| `zzz.py` | 寝顔の頭の上に浮かぶ z（201〜203）。画布は 256x256 |
| `trim.py` | 正装と布団の飾り。レース、フリル、真珠つきの宝石、リボンの布、撚り紐、房、刺繍、織り柄、キルトの縫い目 |
| `build_shell.py` | SVG の絵を 1/4 に縮めて、`shell/master/` の画像を書き出す（900 と 901 以外） |
| `ato5.svg` / `ato5.png` | 素の立ち絵（924x1840。シェルの 4 倍） |
| `outfits.png` | 着せ替えの見本。右下は、ナイトキャップを外した姿 |
| `parts.png` | 部位の一覧（名前と id） |
| `dress` / `futon` / `clock` / `clock11` / `zzz` の `.svg` と `.png` | それぞれの絵（シェルの 4 倍） |
| `dress-parts.png` / `futon-parts.png` / `clock-parts.png` | それぞれの部位の一覧 |
| `surfaces/` | 表情ごとの SVG と PNG、顔を並べた見本 `sheet.png` |

```
python devtools/svg/ato5.py            素の立ち絵
python devtools/svg/ato5.py --parts    部位の一覧
python devtools/svg/faces.py [番号...]  表情（番号を書かなければ全部）
python devtools/svg/dress.py           正装（futon.py、clock.py も同じ。どれも --parts で部位の一覧）
python devtools/svg/zzz.py             Zzz
python devtools/svg/outfits.py         着せ替えの見本
python devtools/svg/popup.py           頭の飾りの見本
python devtools/svg/collision.py       当たり判定を作り直す（--show 出力.png で、絵に重ねて見る）
python devtools/svg/build_shell.py [番号...]  シェルの画像（0、10、30、40、201、31〜36。書かなければ全部）
```

Python 3 と `playwright`、`Pillow`、`numpy`、Chrome が要ります（`collision.py` は `opencv-python` も）。SVG と PNG は生成物なので、直接直さず、スクリプトを直して描き直します。

- **座標**: 924x1840 の画布で書きます。シェルの座標（231x460）の 4 倍です。`P('x,y x,y ...')` が点の並びで、`c` を付けた点は角になります。
- **部位を外す・差し替える**: `draw(hide=['cap'])` で外し、`draw(swap={'cap': 関数})` で別の描き方に差し替えます。部位は、ほかの部位に隠れる所まで描いてあるので、帽子、時計、枕、縦ロール、後ろ髪などは、1 つ外しても穴があきません（縦ロールの下には、まっすぐな横髪があります）。前髪の影は、前髪の形から自動で描かれます。
- **服の下の体は描いていません。** 上着とズボンは、外さずに、別の服に差し替えて使います。
- **色違い**: `draw(palette=dict(cloth='#FBD9E4', cloth_shade='#F0B3CB'))` のように、`COLORS` の名前で色を替えます。
- **ほかの絵も同じ使い方です**: `dress.draw(hide=['tiara'])`、`futon.draw(palette=dict(quilt='#2F5A8B'))`、`clock.draw(swap={'eyes': clock.eyes_wide})`。正装の手は手袋（`gloves`）と一緒に描いてあり、素手はありません。
- **描画の揺らぎ**: GPU で描くと、同じ SVG でも Chrome を起動するたびに画素が変わることがあるので、`pen.py` の `render` は `--disable-gpu` を付けて CPU で描きます。それでも Chrome の版や PC が変われば変わりうるので、直していない絵まで変わらないよう、`build_shell.py` には直した絵の番号を付けます。
- **布団の場所**: 辞書の `ATO5_FUTON_PART`（`dic/ato5/boot.dic`）が、帽子、枕、リボン、裾を座標で分けています。位置を動かしたら、そちらも見直します。
- **パジャマを足す**: `outfits.py` の `OUTFITS` に番号（37 以降）を足し、`surfaces.txt`（`surface1037` と `animation37`）、`descript.txt`（`bindgroup37` と `menuitem`）、`surfacetable.txt`、`GHOST.md` にも足します。柄（`weave`）は、布の面（`fabric`）ごとに、影としわの下へ敷かれます。素の絵の上に重ねるので、素の絵より小さい輪郭にはできません。上着やズボンの絵（`ato5.py`）を直したら、パジャマも全部書き出し直します。
- **帽子の下の髪**: `crown-top` は、ナイトキャップを外したときだけ見える髪です。帽子の輪郭からはみ出さないように描きます。
- **表情と組み合わせる**: `draw(hide=['cap'], swap=faces.swaps(21))`。表情を足すときは、`FACES` に番号を足します。
- **目の形を直すとき**: まぶたの線（`LASHES`、`FACES` の `lashes`）を直すと、まつ毛、白目の上の縁、目尻の回り込みが一緒に動きます。まぶたの線は 1 本の 3 次ベジェに当てはめる（`smooth`）ので、点は大まかな位置でかまいません。まつ毛は、帯、目尻の跳ね、回り込みを 1 つの閉じた形で描きます（`lash`）。`EYES`（`eyes`）に書くのは、下の縁、瞳の輪郭、瞳孔、大きい光の高さだけです。
- **瞳の色と光**: 描き方はゴースト「悪役令嬢クローディア」に合わせてあります。濃い縁、山型の明るい帯 2 段、縦長の瞳孔、左上の大きい光と、右下の横長の小さい光です。帯の高さ、瞳孔の大きさ、光の大きさは、瞳の幅と、瞳孔から瞳の底までの長さから決まります（`iris`、`glints`）。
- **縦ロール**: `drill`（`ato5.py`）が、1 本の帯をらせんに巻いて描きます。渡すのは、上と先の位置、巻きの幅の並び（最後が毛先）、巻く向きだけです。帯の形は `ROLL_OUT` などにあり、正装も同じ関数を使います。位置や幅を変えたら、後ろ髪との間に透けた隙間ができていないか確かめます。
- **見栄えを体の構造より優先する**: まつ毛と眉は、前髪より手前に描き、顔の輪郭からはみ出させてかまいません。

シェルの `surface0.png` は、ナイトキャップをかぶっていません（帽子は、既定で着ける着せ替え `cap.png`）。`flatten-surface.py` は、既定の着せ替えも重ねた絵を出します（`--bare` で重ねない）。

シェルの表情は、surface0 に顔の部品 `face<N>.png`（surface0 と違う画素を 3px 膨張させて切り抜いたもの。アルファは 0 か 255 だけ。左上は surface0 の左上）を、`surfaces.txt` の `element` で重ねたものです。1 枚の絵で見たいときは `python devtools/flatten-surface.py <番号> <出力.png>` を使います（アイコン、メニュー、サムネイルの道具も使います）。置き時計ゅうの 11（刮目）も、surface10 に `face11.png` を重ねたものです。

## 立ち絵を直したら

1. `ato5.py` や `faces.py`（正装なら `dress.py` など）で、絵を描き直して見る。
2. `build_shell.py <番号>` で、直した絵を書き出す。
3. 形や部位が変わったら、`collision.py` で当たり判定を作り直す。ukagaka-developer の `check-shell.ps1` と `dump-surface.ps1`（`-Compare HEAD`、`-Animation`、`-Bind '明暗,ダーク'`）で確かめる。
4. 立ち絵を使う素材を作り直す: `make-icon.ps1`、`make-menu.ps1`、`make-thumbnail.ps1`、`make-site-images.py`（下の表）。`.ukagaka/icon.png` は `ghost/master/icon/awake.png`、`.ukagaka/preview/sakura.png` は `flatten-surface.py 0` の出力、`kero.png` は `flatten-surface.py 10` の出力に入れ替える（正装と布団は、素材に使っていない）。

## 表情を足すとき

`faces.py` の `FACES` に番号（26 以降）を足し、`surfaces.txt` に `surface.append<N>` の `element` と、当たり判定の行（`surface0,1,2,...`）、ダークモードの行（`surface.append0-9,20-25,30,40`）の番号を足します。`surfacetable.txt` と `GHOST.md` の表にも足します。

# バルーン、右クリックメニュー、サムネイル、トレイのアイコンの作り直し

どれも Windows PowerShell 5.1 だけで描きます（画像生成 AI は使いません）。キャラクターの絵は `shell/master/` の画像を使うので、シェルを描き直したらメニューとサムネイルも作り直します。

| スクリプト | 作るもの | 日本語の文字 |
|---|---|---|
| `devtools/balloon/make-balloon.ps1` | 同梱バルーン `ato5fun/`（画像すべてと、`devtools/balloon/text/` のテキストのコピー） | `devtools/balloon/text/` |
| `devtools/dark/make-dark-layer.ps1` | `shell/master/surface900.png`（\0、231x460）と `surface901.png`（\1、117x224）。ダークモードの立ち絵を暗くする、黒で半透明の層（`-Alpha` で濃さ、`-Red` `-Green` `-Blue` で色） | なし |
| `devtools/menu/make-menu.ps1` | `ghost/master/menu/menu_*.png`（\0 用）と `menu_clock_*.png`（\1 用）、SSP のダークモード用の `menu_dark_*.png` と `menu_clock_dark_*.png` | なし |
| `devtools/thumbnail/make-thumbnail.ps1` | ルートの `thumbnail.png`（560x315） | `devtools/thumbnail/text.txt` |
| `devtools/site/make-site-images.py`（Python） | 紹介サイト `site/img/` の画像（立ち絵、表情の切り抜き、favicon、OGP `ogp.png` 1200x630）。`thumbnail.png` と同じ夜空の絵柄 | OGP の文字だけスクリプトの中 |
| `devtools/stamp/make-stamp.py`（Python、Pillow） | スタンプ帳プラグイン用の `ghost/master/stamp/stamp1.png` 〜 `stamp3.png`（32x32）。5分を指す時計が、半分 → ななめ → 完成 | なし |
| `devtools/icon/make-icon.ps1` | タスクトレイのアイコン `ghost/master/icon/awake.png`（surface0 の顔。静止画）と `nap.png`（surface21 の寝顔に z → zZ → zZz。1 コマ 0.9 秒の APNG） | なし |

```
powershell -NoProfile -ExecutionPolicy Bypass -File devtools/balloon/make-balloon.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File devtools/menu/make-menu.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File devtools/thumbnail/make-thumbnail.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File devtools/icon/make-icon.ps1
```

- `ato5fun/` の中は生成物です。直接直さず、スクリプトか `devtools/balloon/text/` を直して作り直します。
- バルーンの本文は、1 行に全角 25 文字（`font.height,14`）、\0 は 10 行、\1 は 5 行入ります。トークは SSP 標準のバルーン「ssp」（24 文字 × 10 行、相方 5 行）で書かれてきたので、それより狭くしないこと。大きさや文字を変えるときは、`descript.txt` の行数の説明と `validrect` も合わせます。
- ダーク用のバルーン（4〜7 番。4/5 がふつうの大きさ、6/7 が縦長。奇数は右向き）は、同じ形を夜の配色で描いたものです。`make-balloon.ps1` の `$lookSD`（深いすみれ色の枕カバー）と `$lookKD`（くるみ色の置き時計）で色を決め、文字の色は `text/dark-sakura.txt` と `text/dark-kero.txt` が `balloon?4s.txt` 〜 `balloon?7s.txt` になります。使うのは辞書の `ATO5_DARK_APPLY`（`ghost/master/dic/ato5/main.dic`）で、ダークモードのとき `\b[4]` を差し込みます（立ち絵の着せ替えも同じ関数が差し込みます）。矢印、マーカー、入力ボックス、サムネイルは、ふつうのままです。ふつうのバルーンの高さや行数を変えたら、ダーク用も同じ高さにそろえます。
- 配色: \0 は、パジャマの水色の地（250,249,255 → 232,237,252）、髪のラベンダーの縁（122,86,165）、ナイトキャップの桃色のステッチ（236,145,186）、月の黄色（240,196,104）、夜のすみれ色の文字（62,47,91）。\1 は、クリーム色の文字盤（254,248,238 → 245,229,206）、木の枠（190,125,88）、真鍮（222,180,102）、胡桃色の文字（74,44,28）。メニューの文字色は `ghost/master/dic/ato5/mouse.dic` の `ATO5_MENU_COLOR` にもあります。
- 「11時55分」（あと5分）の針は、バルーンの \1 の透かしと、\1 のメニューのサイドバーの文字盤にあります。
- トレイのアイコンは、SSP 2.9.40 以降で PNG と APNG を読めます（それより前の SSP は .ico しか読めないので、SSP の標準のアイコンになります）。`make-icon.ps1` は `image.ps1` で切り抜いたコマを、自前で APNG につなぎます。
- スクリプトは ASCII だけで書いてあります（BOM のない日本語は 5.1 で文字化けするため）。日本語はテキストファイルに置きます。

# 以前の方法: 画像生成 AI による顔の差し替え（今は使っていない）

**`make-face.ps1` と `devtools/face/compose-face.py` を実行しないでください。** SVG から作った `shell/master/face<N>.png` を上書きし、今の surface0 とは合わない部品になります。以前の表情の生成元（`devtools/face/src/`）と作り方の記録として残してあります。以下は、当時の説明のままです。

あと5分ちゃんのシェルの表情（surface1〜9、20〜25）は、どれも **surface0 の顔の部分だけを画像生成 AI で描き直したもの** です。シェルに入っているのは、surface0 と、顔の部品 `shell/master/face<N>.png`（左上を surface0 の左上にそろえ、顔のまわり以外は透明。右と下の透明な部分は切り落としてある）だけで、`surfaces.txt` の `element` で SSP が重ねます。髪、帽子、体、時計、枕は surface0 そのものなので、surface0 の顔の外を直せば、全部の表情に効きます。新しい表情も、同じ方法で足せます。

表情を 1 枚の絵として見たいとき（アイコン、メニュー、サムネイルを作る道具も、これを使います）は、`python devtools/flatten-surface.py <番号> <出力.png>` で、`surfaces.txt` の `element` どおりに重ねた画像を作れます。置き時計ゅうの 11（刮目）も、surface10 に目の部品 `face11.png` を重ねたものです（`build_shell.py` が、表情と同じように切り抜きます）。

各表情の生成元の画像は `devtools/face/src/surface<N>.png` にあります（20 だけは、前の段階の全身の絵 1024x1536 から作ったもの。ほかは手順 2 の `head.png` を描き直した 1024x1024）。20 は髪で位置を合わせると顔の中身が 5 ドットほど下にずれるので、目と口だけを 5 ドット上げてから部品にしています（`RECIPES` の `nudge` と `NUDGE_AREAS`）。さらに、あごと頬の輪郭のまわりは、消しマスク `devtools/face/src/surface20-erase.png` で部品から外し、surface0 の線を使っています（`RECIPES` の `erase`。グレースケールで、255 のところは部品を消し、0 のところは残します。左上はサーフェスの左上）。部品を手で直したくなったら、`face<N>.png` を直接いじらず、このような消しマスクを作って `erase` に書きます（直接いじると、`--all` で消えてしまいます）。合成のしかたを直したら、`python devtools/face/compose-face.py --all` で全部の部品を作り直せます（表情ごとの設定は `compose-face.py` の `RECIPES`）。

このフォルダ（`devtools/`）は開発用です。nar にもネットワーク更新にも入りません（`.narignore`）。

## 用意するもの

- Windows PowerShell 5.1（Windows に入っているもの）
- [ukagaka-developer](https://github.com/ukatech/ukagaka-developer) スキルの `scripts/image.ps1`
  - Claude Code にプラグインとして入っていれば、自動で見つけます。
  - 見つからないときは `-ImageTool <image.ps1 のパス>` を付けるか、環境変数 `UKAGAKA_IMAGE_PS1` に設定します。
- 画像を編集できる画像生成 AI（このシェルは gpt-image で作りました。ほかの AI でもかまいません）
- 手順 4 の合成と `flatten-surface.py` に、Python 3 と `numpy`、`opencv-python`、`Pillow`（`pip install numpy opencv-python pillow`。`flatten-surface.py` は `Pillow` だけ）

## 手順

### 1. 番号を決める

`GHOST.md` の「キャラクターとサーフェス」を見て、空いている番号を選びます。

| 番号 | 用途 |
|---|---|
| 0〜9、25 | UKADOC の「サーフェスIDの割り振り」の事実上の標準（0 素、1 照れ、2 驚き、3 不安、4 落ち込み、5 微笑み、6 目閉じ、7 怒り、8 冷笑、9 照れ怒り、25 歌）。すべて使用済み |
| 20〜24 | このゴースト独自の表情（眠そう、寝顔、あわて、拗ね、高笑い） |
| 26 以降 | 新しい独自の表情に使う |
| 10 | 相方のダミー。使わない |
| 101、102、201〜203 | アニメーションの部品。使わない |

### 2. 元の画像を作る（prepare）

ゴーストのフォルダで、次を実行します。

```
powershell -NoProfile -ExecutionPolicy Bypass -File devtools/make-face.ps1 prepare
```

surface0 の頭の部分（x=40, y=20 から 176x176）を切り出して白背景に置き、1024x1024 に拡大した `head.png` ができます。作業フォルダは `%TEMP%\ato5fun-face` で、`-WorkDir` で変えられます。

### 3. 画像生成 AI で表情だけを描き直す

`head.png` を入力にして、**表情だけを変える**編集をさせます。出力は 1024x1024 の正方形にします。プロンプトには「変えるところ」と「変えないところ」を分けて書きます。英語のほうが安定します。

```
Change ONLY the facial expression of this anime girl. New expression: <ここに表情を具体的に>
KEEP EXACTLY: the same art style, line weight, colors, hair (purple, ahoge, drills),
pink nightcap with white pompom, pajama collar, the clock, framing, size and position
of the head, white background. Do not move or redraw anything outside the face
(eyes, eyebrows, mouth, cheeks). Do not add hands.
```

表情の書き方の例（実際に使ったもの）:

| 表情 | `New expression:` の後に書いたこと |
|---|---|
| 照れ | shy / embarrassed — strong pink blush across both cheeks and nose, eyes glancing slightly to the side, small closed wavy embarrassed smile |
| 驚き | surprised — eyes wide open with small pupils, eyebrows raised high, small round open mouth ("oh!"), no blush |
| 冷笑 | cold sneer / condescending smirk of a haughty noble lady — half-lidded eyes looking down her nose, lopsided smug smirk |
| 歌 | singing softly — eyes gently closed in a peaceful happy curve, mouth open in a small rounded "la~" singing shape. Do NOT add music notes |

コツ:
- gpt-image では、編集の細かさ（complexity）を low にすると、元の絵から離れにくくなります。1 回に 2 枚出して、良いほうを選びます。
- プロンプトの KEEP EXACTLY には「the face outline / jawline / chin shape and position, the bangs (every hair strand of the fringe in the same shape and position, strand tips in the same place)」も入れます。前髪の房や輪郭がずれると、合成で二重になります。
- 目の大きさや鼻ちょうちんなど、外したくない特徴ははっきり書きます（例: `LARGE glossy teary irises ... NOT tiny dot pupils`、`a LARGE round translucent pale-blue snot bubble`）。
- 生成元は `devtools/face/src/surface<N>.png` に保存しておきます。
- 顔の外（髪の上など）に描かれた記号は、次の手順で切り落とされます。怒りマークや汗を残したいときは、手順 4 の `-ExtraMask` を使います。音符などの記号は描かせないほうが無難です。

### 4. 顔の部品を作る（compose）

```
powershell -NoProfile -ExecutionPolicy Bypass -File devtools/make-face.ps1 compose -Generated <生成した画像.png> -Surface 26
```

`devtools/face/compose-face.py`（Python）を呼んで、次の処理をして、顔の部品 `shell/master/face26.png` を書き出します。
1. 生成した画像を元の位置（40,20 から 176x176）に戻し、顔の周りの髪・帽子・襟を手がかりに、surface0 へ精密に位置合わせする（ECC。4 倍の大きさで合わせてから縮小）
2. surface0 と違うところだけをマスクにする（顔の範囲の中だけ）。新しい顔の線と、新しい顔には無い surface0 の線（元の眉や目）の両方が入るので、surface0 の眉や目が透けて二重になることがない
3. マスクを部品のアルファにする。芯は不透明で、ぼかしは外側の、両方の画像が一致しているところだけに入れる。マスクの外は透明で、右と下の透明な列・行は切り落とす（左上は surface0 の左上のままなので、`0,0` に重ねられる）

最後に 1 行の JSON を出します。`shift` は位置合わせで動かした量（ピクセル）で、ふつうは 0.2 以下です。大きいときは、生成で頭の位置や前髪がずれています。`changed` は surface0 と違う範囲、`ghost_px` は「surface0 の線が透けて残った画素」で、0〜数個なら問題ありません。

- **顔の外の記号も残す**: 楕円を足します。`x,y,幅,高さ` を surface の座標で書きます。7（怒りマーク）と 3（汗）は、右上に次の楕円を足して作りました。
  ```
  ... compose -Generated <png> -Surface 7 -ExtraMask '138,56,26,28'
  ```
- **試しに作る**: `-Out <別の場所.png>` で、部品ではなく、surface0 に重ねた 1 枚の絵をシェルの外に書き出せます。
- **作り直す**: すでにある番号には書き込みません。上書きするときは `-Force` を付けます。

拡大して（手順 6 の `dump-surface.ps1 -Compare HEAD` など）、継ぎ目、前髪の房の二重、眉の分岐、顔の外に残った描きかけの線がないか確かめます。前髪や眉が二重になるのは、たいてい生成で前髪がずれたときです。合成をいじるより、手順 3 で前髪を保つよう念を押して作り直すほうが早いです。

### 5. シェルの設定に足す

`shell/master/surfaces.txt` に、部品を重ねる定義を足します（ほかの表情の `surface.append` と同じ形）。

```
surface.append26
{
	element0,overlay,surface0.png,0,0
	element1,overlay,face26.png,0,0
}
```

当たり判定は、全表情で共通です。新しい番号を次の行にも足します（`surface.append` は、すでに定義のあるサーフェスにしか効かないので、こちらは必ず足します）。足さないと、その表情のときだけ、頭をなでても眠らなくなります。つついたときの反応も、顔・胴体・頭の区別がなくなります。

```
surface0,1,2,3,4,5,6,7,8,9,20,21,22,23,24,25,26
```

まばたきと口パクは surface0 だけのものです（パーツが surface0 の目と口の形なので、ほかの表情には付けません）。

### 6. 確かめる

ukagaka-developer のスクリプトで確かめます（`<scripts>` はスキルの `scripts` フォルダです）。

```
powershell -NoProfile -ExecutionPolicy Bypass -File <scripts>/check-shell.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File <scripts>/dump-surface.ps1 -Surface 0-30 -Compare HEAD
```

`-Compare HEAD` で、既存の表情が `identical` のまま変わっていないことを確かめます。試験用 SSP（`run-ssp.ps1`）では、`sstp.ps1 -Script '\0\s[26]テスト\e'` で表示を見られます。

### 7. 使う

- `GHOST.md` の表に、番号、表情、使い方の例を書き足します。
- 辞書（`ghost/master/dic/ato5/`）の台詞で `\s[26]` を使います。

## 設定値を変えるとき

`make-face.ps1` の先頭の定数（`$HEAD_X` `$HEAD_Y` `$HEAD_SIZE`）と、`compose-face.py` の先頭の定数（`HEAD_X` `HEAD_Y` `HEAD_SIZE`、顔の範囲 `FACE`）は、このシェルの surface0（231x460）に合わせてあります。シェルの画像の大きさや顔の位置を変えたら、両方を合わせて直します。

## ライセンス

この方法で作った画像も、ほかのシェル画像と同じく The Unlicense です（`LICENSE`）。
