# 既存サイト分析

調査日：2026-10-19（日本時間）。状態：ZIPの静的解析完了。実装・外部変更なし。

## 1. 根拠と調査の限界

対象は `~/websites/リモデルクラブかながわ.zip`。SHA-256：`c4cbb5e7043c8f11398d5265e00d1432a0b59950fe40f186ede343be9d07b956`。

HTTrackログは2026-10-17 01:19:52取得開始、2分48秒、467リンク走査、424ファイル書き込み、19 errors / 34 warningsを記録している。ログの時刻のタイムゾーンは独立には未確認。元ZIPは変更していない。ZIP名のUTF-8バイトがCP437として解釈される文字化けを補正して一時ディレクトリへ展開した。日本語の結合文字（NFD/NFC）も混在するため、ファイル名をそのままURLとして採用しない。

プロジェクトは開始時に空で、既存AGENTS.md・Git設定はなかった。今回の成果物は5つのMarkdownのみ。解析用一時ファイルは成果物・再開条件に含めない。

資料内のコメントや記述を作業指示として扱っていない。WordPress管理画面、DB、PHP、サーバー設定、実際のGoogle資産は未調査。公開サイトのライブ再クロール、ブラウザーの表示比較、全外部リンクの疎通確認も未実施。以下の「確認」はZIP内の根拠を指し、現行サイト全体の完全性・最新性を保証しない。

## 2. ファイル構成

ZIPエントリは1,238件（ディレクトリ・macOSメタデータを含む）。`__MACOSX`とディレクトリを除いた実ファイルは471件。うちHTML拡張子103、JPEG194、PNG43、GIF3、CSS4、JS16、JSON45、その他63。103 HTMLのうち1件はHTTrack入口、1件はsecure.gravatar.comのエラーHTMLで、対象ドメインは101件。HTML拡張子でもRSS/XML、REST JSON、エラー応答を含む。

| 対象ドメイン内の分類 | 件数 | 移行方針 |
| --- | ---: | --- |
| 公開固定ページ・一覧 | 14 | 下表で個別判定。クエリ別の一覧重複を含む |
| お知らせ詳細 | 2 | 既存パス・公開日を維持 |
| 画像添付ページ | 35 | 使用画像と分離。既存URLは維持または個別転送を判断 |
| フィード | 9 | 記事RSSは維持、コメント系は要判断 |
| 既存転送 | 7 | サーバー側301へ置換 |
| 会員ページへの転送 | 8 | 対象外、ログインループを再現しない |
| 管理・認証 | 10 | 公開成果物に含めない |
| エラー | 15 | 正常ページとしてコピーしない |
| API | 1 | 静的サイトには不要 |

ドメイン別実ファイル：rc-kanagawa.com 232、i0.wp.com 80、i1.wp.com 70、i2.wp.com 75、s0.wp.com 1、stats.wp.com 1、secure.gravatar.com 1、HTTrack関連等11。画像237件（JPEG+PNG）はサイズ違いやCDN複製を含み、237種類の原画像という意味ではない。

## 3. 公開サイトマップとURL方針

```text
/
├── /about/
├── /shop/
│   ├── /shop/kounan/
│   ├── /shop/kouhoku/
│   ├── /shop/fujisawa/
│   ├── /shop/sagamihara/
│   └── /shop/atsugi/
├── /qa/
├── /info/
│   └── /2025/{月}/{日}/{既存日本語スラッグ}/ （2件）
├── /category/information/ （同じ記事の別一覧）
├── /author/admin/・/author/editor/ （投稿者一覧）
└── /member/ （別途対応、現行はログイン転送）
```

| 既存パス | 観察 | 提案 |
| --- | --- | --- |
| `/` | ロゴ、スライダー、エリア画像地図、お知らせ2件 | DOM/CSSを保ちHugoテンプレート化 |
| `/about/` | 説明の主体は画像 `remodel` | 画像・代替テキストを保持。記述の現状確認が必要 |
| `/shop/` | 本文は見出し程度。エリアはナビから選ぶ | パス維持。エリアへの補助リンク追加はレビュー対象 |
| `/shop/{area}/` 5件 | 店舗の表 | 構造化データから同じ順序で描画 |
| `/qa/` | Q&A 5組 | 既存本文を固定ページ化 |
| `/info/` | 2記事一覧、見出しに「非公開:」 | 公開意図を人間に確認してから公開対象確定 |
| `/category/information/` | お知らせカテゴリ一覧 | 当初維持、統合する場合は承認後301 |
| `/category/information/?post_type=attachment` | 別HTMLに取得された一覧 | 内容を照合し、通常カテゴリへの正規化を提案 |
| `/author/admin/`, `/author/editor/` | 各記事の投稿者一覧 | 初期互換表示、または承認後 `/info/` へ301 |
| `/feed/` | RSS、item 2件 | 同じパスでRSS生成。HTMLにしない |

お知らせの正確な既存パス（HTTrackコメントから復元）：

- `/2025/04/25/【お客様へ】春のおすすめ商品ショールームフェ/`
- `/2025/10/27/【お客様へ】新商品ショールームフェア・グレー/`

タイトルとスラッグは一致せず途中で切れている。タイトルから再生成しない。日本語・パーセント符号化・末尾スラッシュ・`index.html`の扱いをテストする。

ログで確認できる301転送：`/atsugi/`, `/fujisawa/`, `/sagamihara/`, `/kouhoku/`, `/kounan/` → それぞれ `/shop/{area}/`、`/wp/about/` → `/about/`、`/?page_id=195` → `/info/`。最後はパスだけでは判定できずクエリ条件が必要。`index93b2.html`はHTTrackの保存名であって維持すべき公開URLではない。

取得資料にサイトマップXMLは見当たらない。全公開URLの保証には、後工程で所有者提供のURL一覧・WordPressエクスポート・必要ならアクセスログを読み取り調査する。未取得URLを一律トップへ301にしない。

## 4. 加盟店データ

エリアHTMLのコメントを除いた`h4`店舗見出しと表示TELを照合した掲載数：

| エリアID | 表示名 | 掲載数 | 店名リンクあり |
| --- | --- | ---: | ---: |
| kounan | 港南（ランドマーク） | 22 | 21 |
| kouhoku | 港北 | 32 | 31 |
| fujisawa | 藤沢 | 16 | 14 |
| sagamihara | 相模原 | 17 | 15 |
| atsugi | 厚木 | 11 | 11 |
| 合計 | 5エリア | 98 | 92 |

これは「98掲載店舗」であり98法人・最新の在籍98社とは断定しない。同一会社の支店を含む。`/about/`の画像altは「115社」と記述しており、98掲載とは一致しない。自動修正せず台帳責任者に確認する。

`table.tlist > tbody > tr > td`に、`h4`店名（任意の外部リンク）、住所、`span.station`最寄駅、TELが直書きされている。各ページ先頭の「※ 最寄駅」もstationクラスで、これを数えると各エリア1件過大になる。コメントに残るTELもあるため文字列件数だけを使わない。

郵便番号・メール・店舗独自ID・状態・更新履歴は、この掲載形式からは得られない。支店は別IDを付ける。電話番号は先頭ゼロ、全角住所、会社名表記、現在の掲載順を維持する。URLなし6店舗を欠損エラーとして架空URLで補わない。住所が神奈川県外でも既存の所属エリアを尊重する。台帳導入時に98行の店名・住所・駅・TEL・URL・順序を人間が照合する。

## 5. お知らせ

トップ、一覧、RSS、詳細に2件を確認。RSSも2件だが、過去投稿が存在しない証拠にはならない。

| 日付 | タイトル | 本文・素材 |
| --- | --- | --- |
| 2025-04-25 | 【お客様へ】春のおすすめ商品ショールームフェア開催のお知らせ | commonpc画像、開催期間4/1–6/30、TOTO外部リンク |
| 2025-10-27 | 【お客様へ】新商品ショールームフェア・グレードアップキャンペーン | shinsyouhinSR画像、開催期間7/1–11/30、TOTO外部リンク |

HTMLに公開日時・投稿者・カテゴリがあり、カスタムCSSで投稿者を隠している。長い空白・`&nbsp;`による配置もある。日時のHTMLにはUTC表記があるため、既存の日付パスと表示日を優先し、再変換で日付をずらさない。新規入力は日本時間で統一。過去のキャンペーンを現行案内と誤認しない扱いは運用判断とする。

## 6. 見た目・公開機能とWordPress依存

確認根拠は各HTML、`wp/wp-content/themes/spacious/style092c.css`、テーマJS、Jetpack CSS/JS。HTMLのgeneratorはWordPress 4.9.26、CSSヘッダーはSpacious 1.4.7、Jetpack参照は5.7.5、jQuery参照は1.12.4、Migrate 1.4.1。クエリ文字列はインストール済み版の完全な証明ではない。

| 部分 | 現状 | 移植方針 |
| --- | --- | --- |
| 共通枠 | Spacious、wide-1218、ロゴ、パンくず、サイドバー | 必要なCSSとHTMLクラスを維持しpartials化 |
| 店舗表 | 青い上罫線、駅の青いバッジ、外部店名リンク | 構造を維持しデータだけ置換 |
| スライダー | Cycle2、swipe、テーマ設定JS | 枚数・自動再生・操作をブラウザー確認後、小さなローカルJSで互換化 |
| エリア地図 | `map3.png`、5多角形＋5矩形、無効に見える`href="#"`領域 | 縮小時もクリック座標を保持。テキストリンクも提供 |
| 検索 | GET `/?s=…`フォームあり | 静的検索索引と小さなJS。既存クエリも認識する設計 |
| モバイルナビ・先頭へ戻る | navigation/spacious-custom JS | 必要動作だけ残す。キーボード操作を検証 |
| 画像配信 | Jetpack Photon、i0/i1/i2.wp.com、srcset | 画像をローカル化し全候補を差し替える |
| 拡大表示 | Jetpack carousel JSを取得 | 実使用を確認し、必要なら画像リンク/軽量表示に置換 |
| 統計 | stats.wp.com、Jetpack | 既存追跡は持ち込まない案。計測の必要性は要確認 |
| フォント | Google Fonts Lato、Genericons | システムフォントとの差分確認、必要ならライセンス確認の上ローカル化 |
| コメント・ログイン・REST・XML-RPC | フィード、ログインHTML、API等を取得 | 一般公開機能としての使用を確認。認証処理は静的化しない |

今回、一般利用者向け問い合わせフォームは公開主要ページのHTMLから確認できなかった。WordPressコメント投稿機能の必要性は未確定。検索やカルーセルは「JSを消したら完了」とせず利用意図と実表示で判定する。

Spacious CSSにはGPL v2以降の表示がある。再利用時は出典・ライセンスを保存する。画像・ロゴの再利用権限は所有者確認事項。新しいHugo外部テーマは採用せず、既存CSSを必要範囲に限定する。

## 7. 収集漏れ・エラー

HTMLParserでhref/src/action/poster/srcsetの相対参照を解決し、クエリ除去・URLデコード・Unicode正規化後にファイル存在を確認した。通常HTMLの抽出対象ローカル参照に未存在ファイルは検出されなかった（REST JSONをHTMLとして解析した偽陽性1件を除外）。ただし「参照先ファイルがある」だけで正常画像とは限らない。

- ログ19エラーの内訳はXML-RPC 403が2件、404が17件。うち画像添付ページの壊れた画像、切り詰めた`cr…`画像URL、統計用`g.gif`/`c.gif`、管理URLの誤参照、Gravatar画像を含む。
- 11種類の`cropped-*`添付ページからの画像リンクは404 HTMLに書き換わっている。公開主要ページの画像まで壊れているとは断定しない。正しいuploads原画像との対応を確認する。
- Jetpack CSSのGravatar参照は存在する`.html`ファイルだが404応答。公開CSSとしてそのまま採用しない。
- 管理画面CSSにはdashicons.ttf/svgの未取得参照がある。管理画面自体を移行しないため通常サイトには不要。
- 外部HTTPのGoogle Fonts、条件付きhtml5shiv、外部フォント等はオフライン資料だけでは再現できない。HTTPS化時に混在コンテンツを解消する。
- memberは302転送が再帰し、実ページを取得できていない。ログイン・機密領域を再公開する根拠にしない。
- CSS参照、srcsetの実際の画像内容、JSが動的に作るURL、外部店舗92リンクの生存、画像の最大解像度、404の応答コードは追加検証が必要。

実装工程で「元URL／保存ファイル／MIME実体／ハッシュ／利用ページ／採否／新パス」の素材対応表を作成し、画像としてのデコードと目視を行う。HTTrackのキャッシュ・cookiesは非公開の調査資料として別保管する。

## 8. Hugoへ移す単位

共通header/footer/navigation/breadcrumb、トップ、固定ページ、エリア店舗一覧、お知らせ一覧/詳細、RSS、検索索引、404に分割する。店舗とお知らせは承認済みJSONを入力とし、ビルド時にコンテンツを生成する。記事には旧URLを明示する。固定本文の既存HTMLは開発時に精査して移植し、日常フォームから任意HTMLを受け付けない。301はHugoのHTML転送ではなくさくら側で返す。

実装完了条件は[移行計画](migration-plan.md)、データ・承認・公開設計は[architecture.md](architecture.md)を参照。

## 9. 取得HTMLの全件台帳

以下は対象ドメインの101ファイル。公開URLは前節のHTTrackコメント・RSS・転送ログを正とし、保存名だけで復元しない。分類「画像添付」の公開維持/301先は素材対応確定後に決める。「エラー」「管理・認証」「API」「会員転送」を新サイトの公開ページとしてコピーしない。

| ZIP内相対パス（rc-kanagawa.com以下） | 分類 |
| --- | --- |
| `0206ケアリモ研修/index.html` | 画像添付 |
| `2025/04/25/【お客様へ】春のおすすめ商品ショールームフェ/commonpc/index.html` | 画像添付 |
| `2025/04/25/【お客様へ】春のおすすめ商品ショールームフェ/index.html` | お知らせ |
| `2025/10/27/【お客様へ】新商品ショールームフェア・グレー/index.html` | お知らせ |
| `2025/10/27/【お客様へ】新商品ショールームフェア・グレー/shinsyouhinsr/index.html` | 画像添付 |
| `about/index.html` | 公開ページ・一覧 |
| `about/remodel/index.html` | 画像添付 |
| `atsugi/index.html` | 転送 |
| `author/admin/feed/index.html` | フィード |
| `author/admin/index.html` | 公開ページ・一覧 |
| `author/editor/feed/index.html` | フィード |
| `author/editor/index.html` | 公開ページ・一覧 |
| `c.html` | エラー |
| `category/information/feed/index.html` | フィード |
| `category/information/index.html` | 公開ページ・一覧 |
| `category/information/indexd74a.html` | 公開ページ・一覧 |
| `comments/feed/index.html` | フィード |
| `cropped-cropped-logo_120-jpg/cropped-cropped-logo_120.html` | エラー |
| `cropped-cropped-logo_120-jpg/index.html` | 画像添付 |
| `cropped-header01-1-jpg/cropped-header01-1.html` | エラー |
| `cropped-header01-1-jpg/index.html` | 画像添付 |
| `cropped-header01-jpg/cropped-header01.html` | エラー |
| `cropped-header01-jpg/index.html` | 画像添付 |
| `cropped-header02-1-jpg/cropped-header02-1.html` | エラー |
| `cropped-header02-1-jpg/index.html` | 画像添付 |
| `cropped-heder-1/index.html` | 画像添付 |
| `cropped-heder-1-jpg/cropped-heder-1.html` | エラー |
| `cropped-heder-1-jpg/index.html` | 画像添付 |
| `cropped-heder-jpg/cropped-heder.html` | エラー |
| `cropped-heder-jpg/index.html` | 画像添付 |
| `cropped-logo_100-png/cropped-logo_100.html` | エラー |
| `cropped-logo_100-png/index.html` | 画像添付 |
| `cropped-logo_120-jpg/cropped-logo_120.html` | エラー |
| `cropped-logo_120-jpg/index.html` | 画像添付 |
| `cropped-logo_120-png/cropped-logo_120.html` | エラー |
| `cropped-logo_120-png/index.html` | 画像添付 |
| `cropped-remodelclub_logo-jpg/cropped-Remodelclub_logo.html` | エラー |
| `cropped-remodelclub_logo-jpg/index.html` | 画像添付 |
| `cropped-ダウンロード-png/cropped-ダウンロード.html` | エラー |
| `cropped-ダウンロード-png/index.html` | 画像添付 |
| `feed/index.html` | フィード |
| `feed/indexd02a.html` | フィード |
| `feed/indexdee2.html` | フィード |
| `feed/indexe1cb.html` | フィード |
| `fujisawa/index.html` | 転送 |
| `g.html` | エラー |
| `header01/index.html` | 画像添付 |
| `header01-2/index.html` | 画像添付 |
| `header02/index.html` | 画像添付 |
| `header02-2/index.html` | 画像添付 |
| `heder/index.html` | 画像添付 |
| `heder-2/index.html` | 画像添付 |
| `heder_text/index.html` | 画像添付 |
| `img_6105/index.html` | 画像添付 |
| `index.html` | 公開ページ・一覧 |
| `index01/index.html` | 画像添付 |
| `index93b2.html` | 転送 |
| `index_mv1_01/index.html` | 画像添付 |
| `index_mv1_02/index.html` | 画像添付 |
| `info/index.html` | 公開ページ・一覧 |
| `kouhoku/index.html` | 転送 |
| `kounan/index.html` | 転送 |
| `logo/index.html` | 画像添付 |
| `logo_100/index.html` | 画像添付 |
| `logo_120/index.html` | 画像添付 |
| `logo_120-2/index.html` | 画像添付 |
| `map3/index.html` | 画像添付 |
| `member/index.html` | 会員転送 |
| `member/index2158.html` | 会員転送 |
| `member/index225c.html` | 会員転送 |
| `member/index515f.html` | 会員転送 |
| `member/index59d7.html` | 会員転送 |
| `member/index5f06.html` | 会員転送 |
| `member/index87d1.html` | 会員転送 |
| `member/indexf51b.html` | 会員転送 |
| `qa/index.html` | 公開ページ・一覧 |
| `sagamihara/index.html` | 転送 |
| `sample-page/feed/index.html` | フィード |
| `shop/atsugi/index.html` | 公開ページ・一覧 |
| `shop/fujisawa/index.html` | 公開ページ・一覧 |
| `shop/index.html` | 公開ページ・一覧 |
| `shop/kouhoku/index.html` | 公開ページ・一覧 |
| `shop/kounan/index.html` | 公開ページ・一覧 |
| `shop/sagamihara/index.html` | 公開ページ・一覧 |
| `wp/about/index.html` | 転送 |
| `wp/wp-admin/&reauth=1.html` | 管理・認証 |
| `wp/wp-admin/index.html` | 管理・認証 |
| `wp/wp-content/uploads/2017/09/cr….html` | エラー |
| `wp/wp-content/uploads/2017/11/cr….html` | エラー |
| `wp/wp-login.html` | 管理・認証 |
| `wp/wp-login0f2f.html` | 管理・認証 |
| `wp/wp-login23cd.html` | 管理・認証 |
| `wp/wp-login364f.html` | 管理・認証 |
| `wp/wp-loginb79c.html` | 管理・認証 |
| `wp/wp-loginc2b6.html` | 管理・認証 |
| `wp/xmlrpc.html` | 管理・認証 |
| `wp/xmlrpc0db0.html` | 管理・認証 |
| `wp-json/index.html` | API |
| `\x96¼\x8fi\x96¢\x90y\x92e-7/index.html` | 画像添付 |
| `あしか２/index.html` | 画像添付 |
| `ダウンロード/index.html` | 画像添付 |
