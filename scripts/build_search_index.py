#!/usr/bin/env python3
"""店名簿ページ(public/shop/<エリア>/index.html)から public/search-index.json の
エリア項目を再生成する。お知らせ・Q&A・会社紹介の項目は変更しない。

  python3 -I scripts/build_search_index.py          # 書き換える
  python3 -I scripts/build_search_index.py --check  # ずれがあれば終了コード1

version: 0.01
"""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "public"
INDEX = ROOT / "search-index.json"
AREAS = ["kounan", "kouhoku", "fujisawa", "sagamihara", "atsugi"]


class ShopParser(HTMLParser):
    """<td><h4>店名</h4><p>住所<span class=station>駅</span><br>TEL：番号</p></td> を読む。"""

    def __init__(self):
        super().__init__()
        self.shops = []
        self._cell = None
        self._field = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and self._cell is None:
            self._cell = {"name": "", "addr": "", "station": "", "tel": ""}
        elif self._cell is not None:
            if tag == "h4":
                self._field = "name"
            elif tag == "p":
                self._field = "addr"
            elif tag == "span" and a.get("class") == "station":
                self._field = "station"
            elif tag == "br":
                self._field = "tel"

    def handle_endtag(self, tag):
        if self._cell is None:
            return
        if tag == "td":
            self.shops.append(self._cell)
            self._cell = None
            self._field = None
        elif tag == "h4":
            self._field = None
        elif tag == "span":
            self._field = "addr"

    def handle_data(self, data):
        if self._cell is not None and self._field:
            self._cell[self._field] += data


def area_text(area):
    page = ROOT / "shop" / area / "index.html"
    parser = ShopParser()
    parser.feed(page.read_text(encoding="utf-8"))
    lines = []
    for s in parser.shops:
        tel = s["tel"].replace("TEL：", "").strip()
        parts = [s["name"].strip(), s["addr"].strip(), s["station"].strip(), tel]
        lines.append(" ".join(p for p in parts if p))
    return "\n".join(lines), len(parser.shops)


def main():
    items = json.loads(INDEX.read_text(encoding="utf-8"))
    changed = False
    for area in AREAS:
        text, count = area_text(area)
        url = f"/shop/{area}/"
        for item in items:
            if item["url"] == url:
                if item["text"] != text:
                    item["text"] = text
                    changed = True
                print(f"{area}: {count}件")
                break
        else:
            sys.exit(f"search-index.json に {url} の項目がありません")
    if "--check" in sys.argv:
        if changed:
            sys.exit("search-index.json が店名簿と一致しません。"
                     " python3 -I scripts/build_search_index.py を実行してください。")
        print("search-index.json: 店名簿と一致")
        return
    if changed:
        INDEX.write_text(json.dumps(items, ensure_ascii=False) + "\n", encoding="utf-8")
        print("search-index.json を更新しました")
    else:
        print("変更なし")


if __name__ == "__main__":
    main()
