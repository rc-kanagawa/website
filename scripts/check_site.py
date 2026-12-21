#!/usr/bin/env python3
"""公開ファイル(public/)の簡易チェック。PRごとにGitHub Actionsが実行する。

  python3 -I scripts/check_site.py

検査内容:
  - 内部リンク・画像が実在する
  - 外部リンクは http/https のみ(javascript: などは禁止)
  - target="_blank" には rel="noopener" を付ける
  - 各HTMLに lang・title・文字コード指定がある
  - 店名簿の店数をエリアごとに表示(承認者が増減を確認できる)

version: 0.01
"""
import re
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "public"
errors, warnings = [], []


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.blank_without_rel = [], []
        self.has_lang = self.has_title = self.has_charset = False
        self._in_title = False
        self.title = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html" and a.get("lang"):
            self.has_lang = True
        if tag == "meta" and a.get("charset"):
            self.has_charset = True
        if tag == "title":
            self._in_title = True
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])
        if tag == "a" and a.get("target") == "_blank" and "noopener" not in (a.get("rel") or ""):
            self.blank_without_rel.append(a.get("href", ""))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            self.has_title = bool(self.title.strip())


def check_page(path):
    rel = path.relative_to(ROOT)
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    if not page.has_lang:
        errors.append(f"{rel}: <html lang> がありません")
    if not page.has_title:
        errors.append(f"{rel}: <title> がありません")
    if not page.has_charset:
        errors.append(f"{rel}: <meta charset> がありません")
    for href in page.blank_without_rel:
        errors.append(f'{rel}: target="_blank" に rel="noopener" がありません: {href}')
    for link in page.links:
        if link.startswith(("#", "mailto:", "tel:")):
            continue
        parsed = urllib.parse.urlparse(link)
        if parsed.scheme in ("http", "https"):
            if parsed.scheme == "http":
                warnings.append(f"{rel}: http リンク(https があれば切り替え推奨): {link}")
            continue
        if parsed.scheme:
            errors.append(f"{rel}: 使えないリンク形式 {link}")
            continue
        target = urllib.parse.unquote(parsed.path)
        if not target:
            continue
        base = ROOT if target.startswith("/") else path.parent
        file = (base / target.lstrip("/")).resolve()
        if target.endswith("/") or file.is_dir():
            file = file / "index.html"
        if ROOT.resolve() not in file.parents and file != ROOT.resolve():
            errors.append(f"{rel}: public/ の外を指すリンク {link}")
        elif not file.exists():
            errors.append(f"{rel}: リンク先がありません {link}")


def shop_counts():
    names = {"kounan": "港南", "kouhoku": "港北", "fujisawa": "藤沢",
             "sagamihara": "相模原", "atsugi": "厚木"}
    total = 0
    lines = []
    for key, label in names.items():
        text = (ROOT / "shop" / key / "index.html").read_text(encoding="utf-8")
        n = len(re.findall(r"<h4>", text))
        total += n
        lines.append(f"- {label}: {n}件")
    lines.append(f"- 合計: {total}件")
    return lines


def main():
    pages = sorted(ROOT.rglob("*.html"))
    for page in pages:
        check_page(page)
    summary = ["## 店名簿の件数"] + shop_counts()
    print("\n".join(summary))
    if warnings:
        print(f"\n(参考) http リンク {len(warnings)}件。エラーではありません。")
    if errors:
        print("\nエラー:")
        print("\n".join("- " + e for e in errors))
        sys.exit(1)
    print(f"\nOK: {len(pages)} ページを確認しました")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if out:
        out.write_text("\n".join(summary) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
