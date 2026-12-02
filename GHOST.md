# GHOST.md

このゴーストに固有の情報です。AI エージェントは、作業の前に、`ukagaka-developer` スキルの指示（`AGENTS.md` のスタブが案内します）とあわせて読みます。
作者が自由に書き換えるファイルで、スキルの更新で上書きされることはありません。

## このゴーストについて

- 名前（`ghost/master/descript.txt` の `name`）: あと5分ちゃん（`id`: ato5fun、フォルダ名 `ato5fun`）
- キャラクター（`sakura.name` / `kero.name`）: あと5分ちゃん / なし（`\1` は使わない）
- 作者（`craftman` / `craftmanw`）: Claudia / Claudia（readme の太鼓持ち: ぽな）
- 配布先・ネットワーク更新の URL: https://ponadocs.shillest.net/ato5fun/ （GitHub Pages。`ghost/master/descript.txt` の `homeurl` と、`main.dic` の `On_homeurl` をそろえる）。nar は GitHub Releases の `latest` にも置かれる。嫌ゴ福袋2027 への応募を想定（https://sites.google.com/view/ghost-luckybag2027 ）
- 配布の仕組み: push → `auto check`（`.github/workflows/auto_check.yml`）→ `auto deploy`（`auto_deploy.yml`）が、nar と更新ファイルを Pages に出す
- readme: `readme.md`（Markdown。`ghost/master/descript.txt` の `readme,readme.md`）
- 元にしたテンプレートやゴースト: なし（新規作成）
- SHIORI: YAYA（`yaya.dll` 6.8.6.0 = Tc608-6、YAYA 6）。文字コード: UTF-8
- YAYA の仕様書: https://yaya-shiori.github.io/yaya-docs/ （文法と関数は推測で書かず、ここで確かめる）

## ライセンス

- このゴーストのために作ったもの（辞書、シェル、readme など）: The Unlicense（ルートの `LICENSE`）。改変・再配布自由。
- 同梱物は別: `ghost/master/yaya.dll` は BSD-3-Clause（整備班。バイナリを配る以上、著作権表示とライセンス全文を `readme.md` に載せ続ける。yaya.dll を更新したらそこも確かめる）、`ghost/master/dic/system/` は yaya-dic の The Unlicense。
- 辞書: The Unlicense
- シェル: The Unlicense。画像は画像生成 AI（gpt-image）でこのゴースト用に新規に生成し、`ukagaka-developer` の `image.ps1` で加工したもの。

## 辞書の構成

- 読み込む辞書（`ghost/master/yaya.txt` の `dic` / `dicdir`）: `main.dic`（`dic`）と、`system_config.txt` から `dicdir, dic/system`
- 緊急モード（`yaya_emerg.txt`）: なし
- システム辞書（`ghost/master/dic/system/` など）: yaya-dic の git submodule。編集しない（変更は上流に提案する）

## イベントと辞書ファイルの対応

| ファイル | 主な中身 |
|---|---|
| `ghost/master/main.dic` | すべて。起動（`OnFirstBoot` `OnBoot` `OnGhostChanged`）、終了の引き延ばし（`OnClose`、`ATO5_FAREWELL`）、二度寝（`ATO5_NAP_*`）、マウス（`OnMouseDoubleClick` `OnMouseMove`）、毎秒の状態機械（`OnSecondChange`）、時報（`OnHourTimeSignal`、`ATO5_SNOOZE`）、トーク（`ATO5_TALK` など） |

新しいイベントに反応させるときに書く場所: `main.dic`。関数・変数は `ATO5_` / `ato5_` で始める。状態変数は起動のたびに `ATO5_INIT` で初期化する（新しい状態変数もここに足す）。

- ランダムトークは YAYA の `aitalkinterval` を 0 にして使わず、`OnSecondChange` が `ato5_next_talk` を見て自前で話す（約3～5分に1回）。
- 「あと5分」の長さは `ATO5_UNIT`（300 秒）。延長は残り `ATO5_UNIT*4` までに抑える。
- 再生できないとき（`OnSecondChange` の Reference3 が 1 以外）は状態を進めない。

## キャラクターとサーフェス

| スコープ | キャラクター | 人物像（一人称、口調、性格） | 使えるサーフェス |
|---|---|---|---|
| `\0` | あと5分ちゃん | 寝ぼすけの令嬢。一人称「わたくし」、相手は「あなた」。「～ですわ」「～ですの」「～くださいませ」。何でも「あと5分」で引き延ばす。強がりで、寂しくないふりをする | 0, 1, 2, 3 |
| `\1` | （なし） | 使わない。トークの先頭で `\1\s[-1]` にする | 10（透明なダミー） |

シェルは `shell/master/`（231x460 の 32bit RGBA PNG、`seriko.use_self_alpha,1`）。ナイトキャップ、紫の縦ロール、水色のボタン付きパジャマ、ピンクの目覚まし時計と枕を持った姿。

| 番号 | キャラクター | 表情・内容 | 使い方の例 |
|---|---|---|---|
| 0 | `\0` | 通常。ちょっと得意げな微笑み。ときどき瞬きし（animation0、パーツ 101）、話すと口が動く（animation10、パーツ 102） | 普段の会話、説明 |
| 1 | `\0` | 眠そう。半目であくび、目尻に涙 | 「ふあ……」、あと5分のお願い、寂しさを隠すとき |
| 2 | `\0` | 寝顔。鼻ちょうちんとよだれ。頭の上に z→zZ→zZz が浮かぶ（animation1、パーツ 201-203） | 二度寝中、寝言、寝ぼけての返事 |
| 3 | `\0` | あわて顔。目を見開いて赤面、口が波線 | 驚き、抗議、「急かさないでくださいまし！」 |
| 10 | `\1` | 透明なダミー（4x4） | 相方を表示しないため |

- 当たり判定（`surfaces.txt` の `collision`、surface0-3 共通。先に書いたものが優先）: `Face`（顔）、`Bust`（胴体）、`Head`（ナイトキャップと髪。いちばん奥の大きな範囲で、なでると眠る `OnMouseMove` が使う）。名前と順番は辞書が使うので変えない。
- ツールチップ（`surfaces.txt` の `sakura.tooltips`）: Face / Bust / Head に、さわったときの注意書き
- 画像がない番号、トークで使わないサーフェス（アニメーション用の部品など）: 101（瞬きのパーツ。目だけ）、102（口パクのパーツ。口だけ）、201-203（Zzz のパーツ）
- シェルの一覧（`shell/` 以下と、その作者）: `master`（Claudia。画像は gpt-image で生成）

## トークの書き方

- トークは `\0\s[n]` で始め、`\e` で終える。間は `\w9` を重ねて取る。1 文ごとに `\n` で改行し、話題の切れ目は `\n\n`。
- 表情は台詞の頭で切り替える（眠いときは 1、寝ているときは 2、あわてると 3）。
- 「あと5分」で何かを引き延ばす台詞にする。高慢だが、どこか甘えん坊。

例:

```
"\0\s[0]ねえ、今日のご予定は？\w9\n\s[1]わたくしは、あと5分したら考えますわ。\e"
```

## 独自のルール

- 嫌ゴでも、readme の「安全について」を守る: ファイルの削除・書き換え、ネットワーク通信、音の再生、点滅などの激しい演出はしない。ウィンドウはゆっくり動かすだけ。シェルのアニメーションも 1 コマ 0.9 秒程度のゆっくりしたものにする。
- 終了の引き延ばしは、何もしなければ必ず終わること、SSP の強制終了でいつでも止められること、OS のシャットダウン時は引き止めないことを守る。
- 挙動を変えたら `readme.md` の説明も合わせる。
