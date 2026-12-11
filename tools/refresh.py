"""Refresh the whole static copy from the live f1wealth.com.

    python3 tools/refresh.py

1. Lists every page, post and (non-empty) category on the live site via its WordPress API.
2. Copies them, with their assets, into this project (tools/mirror_pages.py).
3. Rebuilds the search index (tools/build_search_index.py).
4. Rebuilds the search results page (tools/build_search_page.py).

Then review the changes with `git status` / `git diff`, commit and push;
Vercel deploys main automatically.

Author archives are not copied: the live site redirects them to the homepage,
and vercel.json does the same on the copy.
Needs only Python 3 (standard library).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mirror_pages import SITE, fetch, mirror  # noqa: E402
from build_search_index import build_index  # noqa: E402
from build_search_page import build_search_page  # noqa: E402


def live_urls():
    urls = []
    for kind in ("pages", "posts"):
        urls += [it["link"] for it in json.loads(fetch(f"{SITE}/wp-json/wp/v2/{kind}?per_page=100&_fields=link"))]
    cats = json.loads(fetch(f"{SITE}/wp-json/wp/v2/categories?per_page=100&_fields=link,count"))
    urls += [c["link"] for c in cats if c["count"] > 0]
    return sorted(set(urls))


def main():
    urls = live_urls()
    print(f"1/3 copying {len(urls)} pages, posts and categories from {SITE} ...")
    ok = mirror(urls)
    print("2/3 building the search index ...")
    build_index()
    print("3/3 building the search page ...")
    build_search_page()
    print("done" if ok else "done, but some pages failed to copy (see above)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
