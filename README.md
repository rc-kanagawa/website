# rc-kanagawa.com

TOTOリモデルクラブかながわ店会の静的サイトです。HTMLを直接編集し、GitHub Actionsでさくらのレンタルサーバーへ反映します。

> **現在はテスト段階です。** `rc-kanagawa.com`(団体契約のサーバー)には反映しません。反映先は作成者個人のさくらの契約を想定しています。詳しくは [docs/handoff.md](docs/handoff.md)。

## しくみ

```
更新担当者(AIエージェント)が public/ のHTMLを編集してPRを作る
   ↓
PR で自動チェック(check.yml): リンク切れ・危険なリンク・検索データのずれ
   ↓
管理者がGitHub上で内容を確認して Merge
   ↓
deploy.yml が public/ をさくらへアップロード(FTPS・差分のみ)
```

## フォルダ

| パス | 内容 |
| --- | --- |
| `public/` | 公開するファイル一式。ここがそのままサーバーの公開フォルダになる |
| `scripts/` | 検索データの再生成、PR用のチェック(Python標準機能のみ) |
| `.github/workflows/` | `check.yml`(PRチェック)、`deploy.yml`(さくらへ反映) |
| `AGENTS.md` | 更新担当者のAI向けルール |
| `docs/` | 引き継ぎ資料 |

旧リポジトリ(Hugo・Googleフォーム方式の試作)は [rc-kanagawa/website-archive](https://github.com/rc-kanagawa/website-archive) に保管しています(非公開・読み取り専用)。

## 管理者の初期設定(最初の1回)

1. **Secrets**(Settings → Secrets and variables → Actions → Secrets): `FTP_SERVER`、`FTP_USERNAME`、`FTP_PASSWORD`。公開フォルダだけに権限を絞った追加FTPアカウントを使う。
2. **Variables**(同じ画面の Variables): `FTP_SERVER_DIR`(サーバー上の公開フォルダ。末尾は `/`)、`DEPLOY_ENABLED`(`true` にするまで自動反映は動かない)。
3. **main の保護**(Settings → Rules → Rulesets): PR必須、承認1件以上、`check` の成功必須、直接push禁止。
4. **共同作業者**: 更新担当者には Write 権限、管理者には Admin 権限。
5. (任意)**プレビュー**: Cloudflare Pages を `public/` を公開フォルダとして連携すると、PRごとに見た目を確認できるURLが付く。

## ローカルでの確認(任意)

```bash
python3 -I scripts/check_site.py
python3 -I scripts/build_search_index.py --check
python3 -m http.server 8000 --directory public   # http://localhost:8000
```
