# rc-kanagawa.com

TOTOリモデルクラブかながわ店会の静的サイトです。`public/` のHTMLを更新し、GitHub Actionsでさくらのレンタルサーバーへ反映する構成を準備しています。

> **現在はテスト段階です。** 団体契約の本番サーバーには反映しません。`DEPLOY_ENABLED` が未設定または `true` 以外の状態を維持してください。過去のテスト環境の経緯は [docs/handoff.md](docs/handoff.md) を参照。

## 予定している運用

1. 更新担当者がブラウザ上のクラウドAIへ編集を依頼する。AIは新しいブランチで作業し、PRを作成する。
2. GitHub Actionsで自動チェックを行い、Cloudflare Pagesで変更内容のプレビューを提供する。
3. 公開責任者がメールのリンクからプレビューを確認し、明示的に承認する。変更された場合は再承認する。
4. 承認連携による確認とGitHubの保護ルールを通過した内容のみをmainへ反映し、さくらへ公開する。

Cloudflareの連携・承認処理は構築および検証後に有効化する。編集担当者やAIは自分で承認・マージ・公開しない。

## フォルダ

| パス | 内容 |
| --- | --- |
| `public/` | 公開するファイル一式。ここがそのままサーバーの公開フォルダになる |
| `scripts/` | 検索データの再生成、PR用のチェック（Python標準機能のみ） |
| `.github/workflows/` | `check.yml`（PRチェック）、`deploy.yml`（さくらへ反映） |
| `AGENTS.md` | 更新担当者のAI向けルール |
| `docs/` | 引き継ぎ資料 |

旧リポジトリ（Hugo・Googleフォーム方式の試作）は [rc-kanagawa/website-archive](https://github.com/rc-kanagawa/website-archive) に保管しています（非公開・読み取り専用）。

## 管理者の初期設定（構築中）

- リポジトリは `rc-kanagawa/website` の1つを利用する。`main` をRulesetsで保護し、PR、自動チェック、指定された承認処理を必須化する。
- 本番用の接続情報は Settings → Environments → `sakura-production` の環境シークレットに登録する。Repository secretsには登録しない。このEnvironmentは `main` ブランチだけが利用できるよう制限する。
- 現行の転送プログラムはFTPS方式。SFTPへの変更を含め、団体契約の本番サーバーの接続方式、接続情報、公開フォルダ、権限、バックアップを確認してから設定する。過去のテスト用接続情報を本番に流用しない。
- `DEPLOY_ENABLED` はリポジトリ変数。承認処理、権限制限、テスト転送、および本番接続先の確認が完了するまで有効化しない。
- 編集担当者は必要最小限の権限で招待し、管理者・公開責任者と分離する。秘密情報や個人連絡先は公開リポジトリに記載しない。

## ローカルでの確認（任意）

```bash
python3 -I scripts/check_site.py
python3 -I scripts/build_search_index.py --check
python3 -m http.server 8000 --directory public   # http://localhost:8000
```
