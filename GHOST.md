# GHOST.md

このゴーストに固有の情報です。AI エージェントは、作業の前に、`ukagaka-developer` スキルの指示（`AGENTS.md` のスタブが案内します）とあわせて読みます。
作者が自由に書き換えるファイルで、スキルの更新で上書きされることはありません。

## このゴーストについて

- 名前（`ghost/master/descript.txt` の `name`）: あと5分ちゃん（`id`: ato5fun、フォルダ名 `ato5fun`）
- キャラクター（`sakura.name` / `kero.name`）: あと5分ちゃん / 置き時計ゅう
- 作者（`craftman` / `craftmanw`）: Claudia / Claudia（readme の太鼓持ち: ぽな）
- 配布先・ネットワーク更新の URL: https://ponadocs.shillest.net/ato5fun/ （GitHub Pages。`ghost/master/descript.txt` の `homeurl` と、`main.dic` の `On_homeurl` をそろえる）。nar は GitHub Releases の `latest` にも置かれる。嫌ゴ福袋2027 への応募を想定（https://sites.google.com/view/ghost-luckybag2027 ）
- 配布の仕組み: push → `auto check`（`.github/workflows/auto_check.yml`）→ `auto deploy`（`auto_deploy.yml`）が、nar と更新ファイルを Pages に出す
- metainfo（[metainfo-standard](https://github.com/ukatech/metainfo-standard)）: ルートの `.ukagaka/`（`descript.txt`、`icon.png` は `ghost/master/icon/awake.png`、`preview/sakura.png` と `kero.png` は surface0 と surface10 の複製）。nar と更新ファイルには入れず（`.narignore`）、skill の `build-site.ps1` が Pages の `https://ponadocs.shillest.net/ato5fun/.ukagaka/` に出す。`ghost/master/descript.txt` の `metainfo` がこの URL を指し、`githubrepo` も書いてある。
  - UUID（`CgSi0GlBdfz+ENbdZTmz4g==`）は metainfo の URL の文字列の MD5 を base64 にしたもの。URL を 1 文字でも変えたら計算し直す。
  - `.ukagaka/` は先頭が `.` のフォルダなので、`auto_deploy.yml` の `actions/upload-pages-artifact` は v3 のままにする（v4 は隠しファイルを含めない）。
  - 立ち絵やアイコンを作り直したら、`.ukagaka/` の複製も入れ替える。
- 同梱バルーン `ato5fun/`（名前「あと5分ちゃん」）: ルートの `install.txt` の `balloon.directory,ato5fun` で nar に同梱する。ゴーストの更新からは `.updateignore` で外し、バルーン自身の更新ファイルは skill の `build-site.ps1` が `https://ponadocs.shillest.net/ato5fun/ato5fun/` に出す（バルーンの `descript.txt` の `homeurl`）。ゴーストの `descript.txt` の `balloon` / `default.balloon.path` で既定のバルーンにしている。`ato5fun/` の中身は `devtools/balloon/make-balloon.ps1` が作るので、直接は直さない（テキストは `devtools/balloon/text/`）
- readme: `readme.md`（Markdown。`ghost/master/descript.txt` の `readme,readme.md`）
- 元にしたテンプレートやゴースト: なし（新規作成）
- SHIORI: YAYA（`yaya.dll` 6.8.6.0 = Tc608-6、YAYA 6）。文字コード: UTF-8
- YAYA の仕様書: https://yaya-shiori.github.io/yaya-docs/ （文法と関数は推測で書かず、ここで確かめる）

## ライセンス

- このゴーストのために作ったもの（辞書、シェル、readme など）: The Unlicense（ルートの `LICENSE`）。改変・再配布自由。
- 同梱物は別: `ghost/master/yaya.dll` は BSD-3-Clause（整備班。バイナリを配る以上、著作権表示とライセンス全文を `readme.md` に載せ続ける。yaya.dll を更新したらそこも確かめる）、`ghost/master/dic/system/` は yaya-dic の The Unlicense。
- 辞書: The Unlicense
- 同梱バルーン、右クリックメニューの画像（`ghost/master/menu/`）、サムネイル（ルートの `thumbnail.png`）: The Unlicense。`devtools/balloon/`、`devtools/menu/`、`devtools/thumbnail/` のスクリプトで描いたもの（キャラクターの絵はシェルの画像）
- シェル: The Unlicense。画像は画像生成 AI（gpt-image）でこのゴースト用に新規に生成し、`ukagaka-developer` の `image.ps1` で加工したもの。

## 辞書の構成

- 読み込む辞書（`ghost/master/yaya.txt` の `dic` / `dicdir`）: `main.dic`（`dic`）と、`system_config.txt` から `dicdir, dic/system`
- 緊急モード（`yaya_emerg.txt`）: なし
- システム辞書（`ghost/master/dic/system/` など）: yaya-dic の git submodule。編集しない（変更は上流に提案する）

## イベントと辞書ファイルの対応

| ファイル | 主な中身 |
|---|---|
| `ghost/master/main.dic` | すべて。起動（`OnFirstBoot` `OnBoot` `OnGhostChanged` `OnGhostCalled` `OnVanished`。共通処理は `ATO5_BOOT`、あいさつは `ATO5_GREETING`）、切り替え（`OnGhostChanging`）、呼び出し（`OnGhostCalling` `OnGhostCallComplete`。Claudia のときだけ話す。Claudia に会う前の身支度は `ATO5_DRESS_UP`）、ほかのゴースト（`OnOtherGhost*`）、5分後の返事（`OnAITalk` `OnCommunicate` `OnFileDrop2`）、消滅（`OnVanish*`）、OS の様子（`OnSessionLock/Unlock` `OnSysSuspend/Resume` `OnBattery*` `OnScreenSaverEnd` `OnWindowState*`）、更新・インストール（`OnUpdate*` `OnInstall*`）、終了の引き延ばし（`OnClose` `OnCloseAll`、`ATO5_FAREWELL`）、二度寝（`ATO5_NAP_*`。寝相の寝返り `ATO5_ROLL`、置き時計ゅうの蹴り出し `ATO5_KICK`）、マウスとキー（`OnMouseDoubleClick` `OnMouseMove` `OnMouseWheel` `OnMouseDrag*` `OnKeyPress`）、毎秒の状態機械（`OnSecondChange`）、時報（`OnHourTimeSignal`、`ATO5_SNOOZE`）、トーク（`ATO5_TALK` など）、右クリックメニューの見た目（`OnMouseDown` が押されたキャラを `ato5_menu_scope` に覚え、`On_menu.*` が `ATO5_MENU_FILE` / `ATO5_MENU_COLOR` で \0 用と \1 用を返し分ける。配置とフォントは `ghost/master/descript.txt`）。記録帳（`ATO5_DB`、借金帳 `ATO5_DEBT_*`、ユーザーの遅刻帳 `ATO5_LATE_*` と相殺 `ATO5_SETTLE_TALK`、いつものお帰り `ATO5_HABIT_*`）、トレイのアイコン（`ATO5_TRAY`）、トレイからの通知（`ATO5_NOTIFY`、`OnTrayBalloonClick`）、Windows Update（`OnOSUpdateInfo`、`ATO5_OS_*`）はファイルの末尾 |

新しいイベントに反応させるときに書く場所: `main.dic`。関数・変数は `ATO5_` / `ato5_` で始める。状態変数は起動のたびに `ATO5_INIT` で初期化する（新しい状態変数もここに足す）。起動の入口（`OnBoot` など）は、どれも `ATO5_BOOT` を通す（通さないと、前回の `ato5_close_until` などが残って、起動直後に自分で終了してしまう）。

- 起動をまたいで残す値は INIT で消さない: 記録 `ato5_rec_*`（`ATO5_REC_INIT` が型を整える）、Windows Update の履歴 `ato5_os_*`、ふつうモードの設定 `ato5_normal`（既定は 0 = 嫌ゴ）、切り替え先 `ato5_left_at` / `ato5_left_to`（表示名）/ `ato5_left_ghost`（ゴースト名。戻ってきたときの照合用）、最後に自分で終了した時刻 `ato5_last_bye_at`。起動の入口では、`ATO5_BOOT` を呼ぶ前に読み出す。
- 「5分後に」の予定（`ato5_*_at`）は `OnSecondChange` の elseif の連鎖で発火させる（寝ている間と終了待ちの間は発火しない）。新しく足したら `ATO5_SHIFT`（スリープから戻ったときに後ろへずらす）にも足す。例外は、いつものお帰りの5分前 `ato5_habit_time`。実際の時刻に結びついた予定なので、ずらさない（名前も `_at` で終えない）。10分以上過ぎてから発火の番が来たら、黙って捨てる。
- Windows Update の履歴（`ato5_os_n` `ato5_os_fail` `ato5_os_exec`）は起動をまたいで残し、`ATO5_REC_INIT` で型を整える。起動直後の `OnOSUpdateInfo` は NOTIFY で、`ATO5_BOOT` より先に来ることがあるため、`ATO5_INIT` では消さない。GET で来たときだけ話す（`REQ.COMMAND`）。更新の名前（タイトル）は覚えない。
- 記録帳は SQLite の `ghost/master/ato5.db`（YAYA 6 の `SQLOPEN` など。`.gitignore` と `.narignore` で外している）。触るときは必ず `ATO5_DB` を通す（開いていなければ開き、表を作る。開けなければ 0 を返すので、その機能は黙って休む）。パスは `ATO5_DB_PATH` の 1 か所だけにする（書き方が違うと別の接続になる）。値は必ず `?` のパラメータで渡す。表は 3 つ: `ledger(at, kind, sec)`（借金帳。先延ばしにした秒数。`ATO5_DEBT_ADD` で付ける）、`late(at, kind, sec)`（ユーザーの遅刻帳。ロック・スリープ・最小化・切り替えから5分を超えて戻らなかった秒数。`ATO5_LATE_ADD` で付け、1回に `ATO5_UNIT*12` まで。種類は lock / sleep / minimize / change。スリープから戻ったときに画面がロックされていたら、`OnSysResume` では付けず `OnSessionUnlock` に任せる）と `quit(at, daytype, minute)`（終了を頼まれた時刻。`minute` は朝4時からの分、`daytype` は 1 が土日）。名前、ファイル名、書かれた言葉は入れない。毎秒の処理からは読まない（予測し直すのは、起動のときと、朝4時をまたいだとき）。
- 新しく「あと5分」で先延ばしにする仕組みを足したら、`ATO5_DEBT_ADD` で借金帳にも付ける（種類の名前は `ATO5_DEBT_ADD` のコメント）。
- 遅刻帳の一言 `ATO5_LATE_LINE` は、置き時計ゅうがまだ話していないトークの `\e` の前に付ける（`\0\n\n` で始まり、ゅうの台詞で終わる）。後ろにお嬢の台詞をつなぐときは `\0` を置き直す。相殺 `ATO5_SETTLE_TALK` は、お嬢がいつも自分に有利に間違え（ユーザーの分はトゴ、自分の分は60で割る）、ゅうが両方トイチの正しい計算で訂正する。
- 寝相（`ATO5_NAP_TICK` の寝言の番）: 寝返り `ATO5_ROLL` は画面の中央を基準に左右へずらす（`--base=me` の相対移動は画面の外へ出るので使わない）。その二度寝の間にドラッグで動かされたら（`ato5_nap_dragged`）、寝返りを打たない。置き時計ゅうの蹴り出し `ATO5_KICK` は1回の二度寝に1度まで（`ato5_nap_kick`）。`\1` の吸着を free にして画面の下の隅へ動かし、戻さない（戻すのはユーザーのドラッグ）。
- 文字送りを遅くするのは `ATO5_SLOW(倍率)`（`\![set,balloonwait,倍率]`。スクリプトが終わると SSP が元に戻す）。ふつうモードでは空を返す。
- トレイからの通知（`\![set,trayballoon]`）は `ATO5_NOTIFY` を通し、1起動に `ATO5_NOTIFY_MAX`（2）回まで。予定は `ato5_notify_at`（起動の20～60分後、次は30～60分後）で、`ATO5_SHIFT` でずらす。最小化中は `OnSecondChange` が NOTIFY（Reference3 が 0）になり、返したスクリプトは捨てられるので、最小化中に通知を出す仕組みは作れない。本文に半角のカンマを入れない。Windows 10 以降はトースト通知になり、通知音は Windows の設定しだい（ゴーストが鳴らす音ではないので、「音の再生はしない」の決まりには当たらない、と作者が判断した）。ふつうモードでは出さない。
- タスクトレイのアイコン（`\![set,tasktrayicon]`）は、`ato5_close_until` と `ato5_nap_until` が変わったところで、トークの末尾に `ATO5_TRAY` を付けて直す。毎秒は返さない（話している吹き出しを消してしまう）。ツールチップのテキストにカンマを入れない。画像は `ghost/master/icon/`（`devtools/icon/make-icon.ps1` が作る。`descript.txt` の `icon` と `icon.minimize` も同じ画像）。
- YAYA で、値を使わない関数の呼び出しを文として書くときは `void` を付ける（付けないと、戻り値がトークの候補になる）。
- ユーザーの入力、ファイル名、ほかのゴーストの名前など、外から来た文字列は必ず `ATO5_SAFE` を通してからトークに入れる（`\` がタグに、`%` が環境変数にならないようにする）。
- 相手のゴーストの見分けは `ATO5_WHO`（claudia / emily / self / other）。
- `OnGhostChanging` の Reference0 は切り替え先の本体側の名前、Reference2 は切り替え先のゴースト名（SSP 2.9.41 で確認）。
- 自分で終了すると決めた後（`ato5_bye`）は、割り込みの反応を控える。それでも別れのトークが割り込まれたら、`OnSecondChange` が次の 1 秒で `\-` を返す。

- ランダムトークは YAYA の `aitalkinterval` を 0 にして使わず、`OnSecondChange` が `ato5_next_talk` を見て自前で話す（約3～5分に1回）。
- 「あと5分」の長さは `ATO5_UNIT`（300 秒）。延長は残り `ATO5_UNIT*4` までに抑える。
- 再生できないとき（`OnSecondChange` の Reference3 が 1 以外）は状態を進めない。

## キャラクターとサーフェス

| スコープ | キャラクター | 人物像（一人称、口調、性格） | 使えるサーフェス |
|---|---|---|---|
| `\0` | あと5分ちゃん | 寝ぼすけの令嬢。一人称「わたくし」、相手は「あなた」。「～ですわ」「～ですの」「～くださいませ」。何でも「あと5分」で引き延ばす。強がりで、寂しくないふりをする | 0-9, 20-25（30 の正装は身支度のときだけ） |
| `\1` | 置き時計ゅう | お嬢の置き時計……ではなく、見張りを自称する木の置き時計。ふだんは「ピ。」で始まる無機質なカタカナ（「～デス」「～マセン」）で、時刻と残り時間を秒まで正確に告げる。お嬢の言い訳へのツッコミだけ、カタカナの偽関西弁（「～ヤ」「～ネン」「～チャウ」「～ヤロ」）になる。お嬢を「オ嬢」、ユーザーを「ユーザー様」と呼ぶ。スヌーズボタンは無い（それがネタなので「ジリリ」とは鳴らさない） | 10, 11 |

### 裏設定（お嬢の正体）

- お嬢の正体は、サンク侯爵家の令嬢**ミニュエット・ド・サンク**。名前は舞踏曲のメヌエット（minuet）と英語の minute、家名はフランス語の cinq（5）で、並べると「5分」になる。
- 表の顔: 社交界では「朝のお茶会にいつも一番乗りで、夜会では最後まで優雅に踊りきる令嬢」で通っている（実はその家の「朝のお茶会」は午後三時に始まる）。クロード公爵家の Claudia（同じ作者のゴースト「悪役令嬢クローディア」）とは社交界の友人で、家格は向こうが上なので「Claudia様」と呼ぶ。
- このゴーストの姿は、邸宅の奥の寝室での「とてもじゃないが見せられない」すがた。とくに Claudia には知られたくない。置き時計ゅうは寝室の時計で、この姿を知る唯一の証人。ユーザーは、うっかり寝室に通されてしまった共犯者。
- **あくまでにおわせる程度にとどめる。** 「あと5分」で粘るだらだら令嬢の嫌ゴ、という本筋は変えない。お嬢は本名も家名も名乗らない（ゅうが「ミニュ……」と言いかけて止めるところまで）。readme にも書かない。出す場所は、Claudia との切り替え・呼び出し・起動・終了の反応（`ATO5_CLAUDIA_CHANGING`、`ATO5_CLAUDIA_CHANGED`、`OnGhostCalling`、`OnGhostCalled`、`OnGhostCallComplete`、`OnOtherGhostBooted`、`OnOtherGhostClosed`。正装の surface30 もここだけ）と、ごくたまのトーク `ATO5_SECRET`（自動のランダムトークの約 5%）だけ。
- 表の顔をちらりと見せるのが、正装の surface30。Claudia に呼び出されたとき（`OnGhostCalled`）と、Claudia へ切り替えるとき（`OnGhostChanging`）に、1/4 の確率で慌てて身支度する（`ATO5_DRESS_UP`: `\s[-1]` で姿を消し、置き時計ゅうが数秒だけ実況して、正装で戻る）。切り替えでは、着替えの間を数秒より長くしない（引き止めない決まり）。正装は次のトークの `\s[n]` で、自然にパジャマに戻る。
- 自分から Claudia を呼ぶとき（`OnGhostCalling`、`OnGhostCallComplete`）は、寝ぼけていて誰を呼んだのか気づいていない。呼ばれた Claudia も、見なかったことにする（Claudia 側の `OnGhostCalled_あと5分ちゃん`）。
- Claudia 側にも対応する台詞がある（`GitHub\claudia` の `yaya_change.dic` の「あと5分ちゃん」の節と、`yaya_aitalk.dic` のミニュエットの話）。Claudia は友人を「ミニュエットさん」と呼び、正体に気づいているのかいないのかは、はっきりさせない。設定を変えるときは両方をそろえる。

シェルは `shell/master/`（`\0` は 231x460、`\1` は 117x160。32bit RGBA PNG、`seriko.use_self_alpha,1`）。`\0` はナイトキャップ、紫の縦ロール、水色のボタン付きパジャマ、ピンクの目覚まし時計と枕を持った姿。`\1` は点の目と横一文字の口の、木の置き時計（gpt-image で生成し、アルファを 128 で 2 値化してから box で縮小した。生成画像は本体がわずかに半透明で、周りに薄い光の輪が出るため。lanczos で縮小すると縁の外に薄い輪が出る）。

0〜9 と 25 は UKADOC の「サーフェスIDの割り振り」（事実上の標準）に合わせる。このゴースト独自の表情は 20〜24。0 と 30（正装）以外はすべて、surface0 の顔の部分だけを gpt-image で描き直し、surface0 に合成したもの。合成は `devtools/face/compose-face.py`（Python）で、生成画像を surface0 に位置合わせし、surface0 と違うところだけを貼る（3 と 7 は汗と怒りマークのぶん、範囲を右上に広げてある）。生成元は `devtools/face/src/`（20 は前の段階の全身の絵から、ほかは surface0 の頭部を描き直したもの）で、`python devtools/face/compose-face.py --all` で全部を作り直せる。新しい表情も同じ方法で足す（手順は `devtools/README.md`。`devtools/` は nar に入らない）。21 を変えたら `make-icon.ps1` と `make-menu.ps1`、20 を変えたら `make-thumbnail.ps1` も実行する。

| 番号 | キャラクター | 表情・内容 | 使い方の例 |
|---|---|---|---|
| 0 | `\0` | 素。ちょっと得意げな微笑み。ときどき瞬きし（animation0、パーツ 101）、話すと口が動く（animation10、パーツ 102） | 普段の会話、説明 |
| 1 | `\0` | 照れ。赤面して目をそらし、口が波線 | 「しかたありませんわね」 |
| 2 | `\0` | 驚き。目を見開き、口が小さく「お」 | 「えっ」、思いがけない出来事 |
| 3 | `\0` | 不安。眉が下がり、汗 | 「本当に行ってしまいますの？」 |
| 4 | `\0` | 落ち込み。うつむき、目の上に影 | 5分経ってしまったとき、別れ |
| 5 | `\0` | 微笑み。やわらかく笑う | 褒めるとき、おあいこ |
| 6 | `\0` | 目閉じ。落ち着いて目を閉じる（寝顔ではない） | 考えるとき、約束を守るとき |
| 7 | `\0` | 怒り。眉を吊り上げて歯をくいしばる。怒りマーク | 「急かさないでくださいまし！」、つつかれたとき |
| 8 | `\0` | 冷笑。半目で見下ろし、片方の口角を上げる | 高慢な皮肉、「わたくしは完璧ですもの」 |
| 9 | `\0` | 照れ怒り。赤面して目をそらし、八重歯を見せて叫ぶ | 「べ、別に、寂しくなんてありませんわ」 |
| 20 | `\0` | 眠そう。半目であくび、目尻に涙 | 「ふあ……」、あと5分のお願い、寂しさを隠すとき |
| 21 | `\0` | 寝顔。鼻ちょうちんとよだれ。頭の上に z→zZ→zZz が浮かぶ（animation1、パーツ 201-203） | 二度寝中、寝言、寝ぼけての返事 |
| 22 | `\0` | あわて顔。目を見開いて赤面、口が波線 | あわてたとき、抗議 |
| 23 | `\0` | 拗ね顔。涙目で頬をふくらませる | 寂しくないふり、切り替えられるとき、「申しましたのに」 |
| 24 | `\0` | 高笑い。目を閉じて口を大きく開けて笑う | 得意げなとき、記録更新、「おーっほっほ！」 |
| 25 | `\0` | 歌。目を閉じて口を開けて歌う | 子守唄、自作の歌 |
| 30 | `\0` | 正装（レア）。整えた縦ロールにティアラ、すみれ色のドレスと白いレースの手袋で、手を前に組んで微笑む。姿がまるごと違う（surface0 の顔の差し替えではない）ので、瞬きと口パクはなく、当たり判定も別に書いてある | Claudia に会う前に、慌てて身支度したときだけ（`ATO5_DRESS_UP`）。ほかでは使わない |
| 10 | `\1` | 置き時計ゅうの素。点の目、横一文字の口 | 時報、残り時間、普段の台詞 |
| 11 | `\1` | 刮目。目を丸く見開く（10 の顔だけを差し替えたもの） | ツッコミ、呆れ |

- 当たり判定（`surfaces.txt` の `collision`、surface0-9, 20-25 共通。surface30 は同じ名前で座標だけ別。先に書いたものが優先）: `Face`（顔）、`Bust`（胴体）、`Head`（ナイトキャップと髪。いちばん奥の大きな範囲で、なでると眠る `OnMouseMove` が使う）。名前と順番は辞書が使うので変えない。`\1`（surface10, 11 共通）は `ClockFace`（顔）と `Dial`（文字盤）。`\0` と同じ名前にしない（`Head` のなでなどが時計に効いてしまう）。マウスのイベントは Reference3 で `\0` と `\1` を分ける（`OnMouseDoubleClick` の `\1` は `ATO5_CLOCK_POKE` など、`OnMouseWheel` は `\1` では何もしない、`OnMouseDragEnd` の `\1` は時計の一言）。
- ツールチップ（`surfaces.txt` の `sakura.tooltips` / `kero.tooltips`）: Face / Bust / Head と ClockFace / Dial に、さわったときの注意書き。名前ごとなので、正装の surface30 でも同じ文が出る（Bust は「パジャマのボタン」のまま。正装は一瞬なので許している）
- surface30 の元画像は `devtools/dress/dress-source.png`（gpt-image が surface0 を 768x1536 に拡大した絵を編集したもの）。`image.ps1 edit dress-source.png 'threshold 128' 'resize 231x462 filter=box' 'crop 0,1,231,460'` で作った。
- 画像がない番号、トークで使わないサーフェス（アニメーション用の部品など）: 101（瞬きのパーツ。目だけ）、102（口パクのパーツ。口だけ）、201-203（Zzz のパーツ）
- シェルの一覧（`shell/` 以下と、その作者）: `master`（Claudia。画像は gpt-image で生成）

## トークの書き方

- トークは `\0\s[n]` で始め、`\e` で終える（置き時計ゅうだけが答える短い反応は `\1\s[10]` で始めてよい）。間は `\w9` を重ねて取る。1 文ごとに `\n` で改行し、話題の切れ目は `\n\n`。
- 表情は台詞の頭で切り替える（眠いときは 20、寝ているときは 21、あわてると 22、拗ねると 23、勝ち誇ると 24。標準の 1-9 は表のとおり）。寝ている間の表情は `ATO5_FACE` が返す（21）。
- 「あと5分」で何かを引き延ばす台詞にする。高慢だが、どこか甘えん坊。
- 同梱バルーンに入るのは、1 行に全角 29 文字（半角は 0.5 文字）、`\0` は 11 行、`\1` は 5 行（`\n\n` の空行も 1 行に数える）。1 文がこれを超えると途中で折り返すので、長い文は読点のところで `\n` を入れて分ける。
- 置き時計ゅうとの掛け合いは、話し手が変わるところで `\w9` のあとに `\1` / `\0` を置き、すでに何か言ったほうに戻るときは `\n\n` を入れる。時刻は `ATO5_CLOCK_NOW`、残り時間は `ATO5_CLOCK_LEFT(秒)` で、秒まで正確に言わせる。
- 起動の入口は `ATO5_BOOT` が `\1\s[10]` を付けて置き時計ゅうを出す。`OnWindowStateRestore` も `\1\s[10]` を返す。`\![moveasync]` と `\![set,alignmenttodesktop]` は `\0` のスコープに置く（`\1` の台詞の後ろに付けると、時計のほうに効く）。

例:

```
"\0\s[0]ねえ、今日のご予定は？\w9\n\s[1]わたくしは、あと5分したら考えますわ。\e"
```

## 独自のルール

- 嫌ゴでも、readme の「安全について」を守る: ユーザーのファイルの削除・書き換え、ネットワーク通信、音の再生、点滅などの激しい演出はしない。ゴーストが書き込むのは `ghost/master/` の変数ファイルと記録帳 `ato5.db` だけ。書き込むものを増やしたら、readme の「安全について」も直す。ウィンドウはゆっくり動かすだけ。シェルのアニメーションも 1 コマ 0.9 秒程度のゆっくりしたものにする。
- 終了の引き延ばしは、何もしなければ必ず終わること、SSP の強制終了でいつでも止められること、OS のシャットダウン時は引き止めないことを守る（`OnCloseAll` も `OnClose` と同じ扱い）。
- ゴーストの切り替えとアンインストール（消滅）は引き止めない。嫌味は言ってよいが、`\w` を積んで実質的に拒むことや、`\-` を入れることはしない。
- ドロップされたファイルは開かない・読まない（名前だけ使う）。nar と zip には反応せず、SSP のインストールに任せる。
- ふつうモード（`ato5_normal`、判定は `ATO5_NORMAL`、切り替えはアンカー `\_a[OnAto5Normal,1|0|quit]...\_a`。`\q` の選択肢は待つ間に再生不能になって終了待ちや二度寝が止まるので使わない）では、普段使いの邪魔になるものだけを切る: 終了の引き延ばし（`OnClose` がすぐ `\-`。`ato5_last_bye_at` は残さない）、勝手な二度寝と画面の中央への移動（`ATO5_NAP_BEGIN` を呼ぶところすべて）、頼まれていない入力ボックス（`ATO5_ASK_BOX`）、トレイからの通知（`ATO5_NOTIFY`）、寝ぼけた文字送り（`ATO5_SLOW`）、ファイルのドロップへの応答（応答すると SSP の既定の処理が止まる）、`OnAITalk` の5分待ち。普段使いの邪魔になる仕組みを新しく足したら、`ATO5_NORMAL` で止める。入口は置き時計ゅうのダブルクリック（`ATO5_NORMAL_CHOICE`）と、最初の `OnClose` の選択肢。
- 挙動を変えたら `readme.md` の説明も合わせる。
