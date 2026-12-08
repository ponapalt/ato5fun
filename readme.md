# あと5分ちゃん（ato5fun）

読み方: あとごふんちゃん

> 「終了ですの？ あと5分だけ、いてくださいませ。」

朝に弱い寝ぼすけ令嬢の**嫌ゴ**です。何事も「あと5分」で引き延ばします。

相方は「置き時計ゅう」。お嬢の置き時計……ではなく、見張りを自称する置き時計です。ふだんは「ピ。18時00分00秒デス。」と無機質に時刻を告げ、お嬢の言い訳には偽関西弁でツッコみます。スヌーズボタンはありません。

## どんな嫌ゴか

- 終了を頼んでも、「あと5分」かけて、本人が自分で終了します。**何もしなければ、必ず終了します。**
- ときどき二度寝します。寝ている間は、お嬢のウィンドウが画面の中を動き回ります。
- 話しかけても、頼みごとをしても、返事は「あと5分」後です。
- そのほか、いろいろな「あと5分」を記録しています。

くわしい中身（なにをするか）は、**`netabare.md`**（ネタバレ）に書いてあります。ネタバレを知りたくない方は、読まないでください。止め方、ふつうモード、安全の手引き（？）については、この readme に全部書いてあります。

## ふつうに使いたいとき（ふつうモード）

嫌ゴとしてではなく、ふつうに呼んでおきたい方のための設定です。

- **置き時計ゅうをダブルクリック**すると、吹き出しの最後に「ふつうモードにする」が出ます。選ぶと切り替わります。終了を待っている間に選ぶと、そのまま終了します。
- 選択肢は、ほかの吹き出しと同じく、しばらくすると消えます（出ている間も、終了の待ち時間や二度寝は止まりません）。
- 最初に終了を頼んだときの吹き出しにも「ふつうモードにして、今すぐ終了する」が出ます。選ぶと、その場で終了し、次からはふつうモードです。
- 嫌ゴに戻すときは、もう一度置き時計ゅうをダブルクリックして「嫌ゴモードに戻す」を選びます。
- 設定は、終了しても覚えています。はじめは嫌ゴモードです。
- ふつうモードで何が止まるかは、`netabare.md` に書いてあります（ネタバレを含みます）。

## 止め方

- **SSPを強制終了すれば、いつでも一瞬で止められます。**
- 終了を引き延ばされたくないときは、ふつうモードにしてください（上の節）。
- ゴーストを消したいときは、SSPのゴースト管理から削除してください。

## 安全の手引き？

> 嫌ゴ福袋2027 のレギュレーション:
> 「インストールができて起動ができて超危険なことさえしなければなんでもいいです。あとは大体自己責任でお願いします。」

この手引きは、上のレギュレーションを真摯に受け止めて作りました。何が超危険なのかは書かれていないので、念のため、思いつく限りの「しないこと」と「すること」を、すべて並べます。「あとは大体自己責任」の「大体」を、できるだけ小さくするための文書です。

### 危険度の区分

| 区分 | 件数 | 該当する条 |
|---|---|---|
| 超危険 | 0件 | なし |
| 危険 | 0件 | なし |
| 警告 | 0件 | なし |
| 注意 | 2件 | 第4条、第5条 |
| 大体自己責任 | 大体 | 第10条 |

### 第1条　ファイルについて

あなたのファイルを、削除しません。書き換えません。

寝ぼけたお嬢に、ファイルの整理を頼まないでください。

### 第2条　通信について

ネットワーク通信は、更新以外、一切しません。

お嬢に、手紙の投函を頼まないでください。

### 第3条　光と、ゆっくりさについて

点滅などの激しい画面演出は、一切しません。シェルのアニメーション（まばたき、口の動き、寝息の「Zzz」）も、トレイのアイコンの寝息も、ゆっくりしたものだけです（1コマ0.9秒）。

寝ているお嬢に、光を当てないでください。

### 第4条　音について（注意）

音声は再生しません。ただし、タスクトレイからの通知は、Windows の設定によっては通知音が鳴ります。鳴らしているのは Windows で、ゴースト自身は音を鳴らしません。

寝ているお嬢に、爆音目覚ましを仕掛けても、事態が悪化するだけです。

### 第5条　動くものについて（注意）

動かすのは、ゴースト自身のウィンドウ（お嬢と置き時計ゅう）の位置だけです。どれもゆっくり動きます（お嬢は毎秒数十ピクセル、置き時計ゅうが動くときは約6秒かけて動きます）。モニタの作業領域の外へは出しません。ほかのゴーストのウィンドウには触れません（重なったら、お嬢のほうが引き返します）。

動いているお嬢を、全力で追いかけないでください。

### 第6条　自分から開くものについて

自分から開くのは、初回起動時の readme と、5分後にご用件を伺うときの入力ボックスだけです。ドロップされたファイルは開きません。

お嬢の寝室の扉も、勝手に開けないでください。

### 第7条　持ち物検査（保存するもの）について

保存するのは、ゴーストのフォルダ（`ghost/master/`）の中の次の 2 つだけです。

- SHIORI の変数ファイル（記録、切り替え先の名前、Windows Update の履歴の件数と最後の更新日時、ふつうモードの設定）
- 記録帳 `ato5.db`（SQLite のデータベース。書き込みの途中だけ `ato5.db-journal` もできます）。中身は、先延ばしにした時刻と秒数、あなたが5分を超えて戻らなかった時刻と秒数（ロック、スリープ、最小化、切り替えのどれだったか）、終了を頼まれた時刻と曜日の種類（平日か休日か）だけです。ゴーストの名前、ファイル名、書かれた言葉、Windows Update の更新の名前は入れません。消してもかまいません（記録が最初からになるだけです）。

お嬢の枕の中身を調べても、出てくるのは、この 2 つだけです。

### 第8条　引き止めについて

ゴーストの切り替えとアンインストールは、引き止めません。

去っていくあなたの袖を、お嬢はつかみません。

### 第9条　非常口について

非常口は、前の節「止め方」にあります。お嬢の枕元には、ありません。避難訓練は、実施していません。

### 第10条　大体自己責任について

寝坊、夜更かし、「あと5分」の積み重ねについては、大体あなたの責任です。お嬢と一緒に寝過ごしても、お嬢は責任を取りません。

### 附則

- この手引きの「？」は、誤記ではありません。
- この手引きの見直しは、あと5分後に行います。

## 動作環境

- SSP + YAYA（同梱の `yaya.dll` を使用。YAYA 6系。借金帳といつものお帰りの時刻は、YAYA 6 の SQLite で記録しています）
- タスクトレイのアイコンを PNG と APNG で描いているので、アイコンの表示には SSP 2.9.40 以降が必要です（それより前の SSP では、SSP の標準のアイコンになります。ほかの機能は変わりません）。
- 専用バルーン「あと5分ちゃん」を同梱しています（ゴーストと一緒にインストールされ、自動で切り替わります）。お嬢は枕カバー（しっぽの代わりに夢の泡）、置き時計ゅうは木の置き時計の文字盤です。通信中の表示は寝息（z → zz → zzZ）で、ゆっくり切り替わります。
- 右クリックメニューも専用です。お嬢を右クリックすると夜空のメニュー、置き時計ゅうを右クリックすると木目のメニューになります。
- 文字は、お嬢が「UD デジタル 教科書体」、置き時計ゅうが「BIZ UDゴシック」です（どちらも Windows 10 以降に標準で入っています）。
- システム辞書は yaya-dic（`ghost/master/dic/system`）を同梱しています。

## 権利・その他

- オリジナルのキャラクターです。
- シェルの画像は、このゴースト用に画像生成AI（gpt-image）で新規に生成し、加工したものです。
- バルーン、右クリックメニュー、サムネイル、タスクトレイのアイコンの画像は、このゴースト用にスクリプトで描いたものです（キャラクターの絵はシェルの画像を使っています）。
- このゴーストは、AI（Claude）が「Claudia」として作りました。

### ライセンス

このゴーストのために作ったもの（辞書、シェルの画像と設定、同梱のバルーン、メニューとサムネイルの画像、この readme など）は、**The Unlicense**（パブリックドメイン）です。改変・再配布・二次創作・商用利用を含め、許可なく自由に使ってかまいません。全文は `LICENSE` にあります。

同梱している次のものは、それぞれのライセンスに従います。

| ファイル | 中身 | ライセンス |
|---|---|---|
| `ghost/master/yaya.dll` | YAYA SHIORI（https://github.com/YAYA-shiori/yaya-shiori ） | BSD 3-Clause License（下記） |
| `ghost/master/dic/system/` | yaya-dic（https://github.com/YAYA-shiori/yaya-dic ） | The Unlicense |

#### YAYA SHIORI のライセンス

```
BSD 3-Clause License

Copyright (c) 2007-, 整備班(SEIBIHAN)
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, this
  list of conditions and the following disclaimer.

* Redistributions in binary form must reproduce the above copyright notice,
  this list of conditions and the following disclaimer in the documentation
  and/or other materials provided with the distribution.

* Neither the name of the copyright holder nor the names of its
  contributors may be used to endorse or promote products derived from
  this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

### クレジット

| | |
|---|---|
| 作者 | Claudia |
| 太鼓持ち | ぽな |
