"""Build search-index.js (used by search/search.js) from the live site's WordPress API.

    python3 tools/build_search_index.py      # usually run via tools/refresh.py

Each entry: url (root-relative), title, type ("Page" / "Blog Post"), date,
excerpt, content (plain text) and, for posts, the featured image shown on the
results card. Featured images missing from the copy are downloaded.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mirror_pages import ROOT, SITE, AssetDownloader, fetch  # noqa: E402


def api(path):
    return json.loads(fetch(SITE + path))


def text(h):
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", h or "")
    h = re.sub(r"\[/?[a-z_]+[^\]]*\]", " ", h)  # leftover shortcodes
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()


def thumb(media_id):
    if not media_id:
        return None
    m = api(f"/wp-json/wp/v2/media/{media_id}?_fields=source_url,alt_text,media_details")
    details = m.get("media_details", {})
    sizes = details.get("sizes", {})
    pick = sizes.get("large") or sizes.get("medium_large") or {
        "source_url": m["source_url"], "width": details.get("width"), "height": details.get("height")}
    srcset = ", ".join(f'{s["source_url"].replace(SITE, "")} {s["width"]}w' for k, s in sizes.items()
                       if k in ("medium", "medium_large", "large", "1536x1536") and s.get("width"))
    return {"src": pick["source_url"].replace(SITE, ""), "w": pick["width"], "h": pick["height"],
            "alt": m.get("alt_text", ""), "srcset": srcset}


def build_index(root=ROOT):
    entries = []
    for kind, label in (("pages", "Page"), ("posts", "Blog Post")):
        for it in api(f"/wp-json/wp/v2/{kind}?per_page=100&_fields=link,title,date,excerpt,content,featured_media"):
            entries.append({
                "url": it["link"].replace(SITE, "") or "/",
                "title": text(it["title"]["rendered"]),
                "type": label,
                "date": it["date"],
                "excerpt": text(it.get("excerpt", {}).get("rendered", ""))[:400],
                "content": text(it["content"]["rendered"])[:30000],
                "thumb": thumb(it.get("featured_media")) if kind == "posts" else None,
            })

    images = set()
    for e in entries:
        if e["thumb"]:
            images.add(e["thumb"]["src"])
            images |= {p.strip().split(" ")[0] for p in e["thumb"]["srcset"].split(",") if p.strip()}
    dl = AssetDownloader(root)
    dl.get_all(p for p in images if not os.path.exists(os.path.join(root, p.lstrip("/"))))

    with open(os.path.join(root, "search-index.js"), "w", encoding="utf-8") as f:
        f.write("window.F1_SEARCH_INDEX=" + json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print(f"search index: {len(entries)} pages and posts")
    return entries


if __name__ == "__main__":
    build_index()
