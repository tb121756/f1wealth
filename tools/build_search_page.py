"""Build search/index.html from the live site's search results page.

    python3 tools/build_search_page.py      # usually run via tools/refresh.py

The live results page is used as the template so the layout matches exactly.
Its server-rendered results are removed; search/search.js (kept in the repo,
not generated) fills them in from search-index.js in the visitor's browser.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mirror_pages import (ROOT, SITE, AssetDownloader, asset_refs, fetch,  # noqa: E402
                          localize_assets, static_fixes, ROBOTS_TAG)

# Any query works; it only has to return results so the page has the results layout.
TEMPLATE_URL = SITE + "/?s=retirement"


def build_search_page(root=ROOT):
    page = fetch(TEMPLATE_URL).decode("utf-8")
    AssetDownloader(root).get_all(p for p in asset_refs(page))
    page = localize_assets(page)

    # links to pages that exist in the copy become root-relative
    def fix_href(m):
        q, path = m.group(1), m.group(2) or "/"
        if os.path.exists(os.path.join(root, path.strip("/"), "index.html")):
            return f"href={q}{path}{q}"
        return m.group(0)
    page = re.sub(r"""href=(['"])https?://(?:www\.)?f1wealth\.com(/[^'"#?]*)?\1""", fix_href, page)
    page = static_fixes(page)
    # Search results stay out of Google
    page = page.replace(ROBOTS_TAG, "<meta name='robots' content='noindex, nofollow' />")
    page = re.sub(r"<title>[^<]*</title>", "<title>Search - Financial 1 Wealth</title>", page, count=1)

    # header: query and count are filled in by search.js
    page = re.sub(r'<h1>Results For <span>[^<]*</span></h1>', '<h1>Results For <span id="f1-search-q"></span></h1>', page, count=1)
    page = re.sub(r'<span class="result-num">[^<]*</span>', '<span class="result-num" id="f1-search-count"></span>', page, count=1)

    # results: rendered synchronously inside #search-results, before the theme's scripts lay them out
    start = page.index('<div id="search-results"')
    open_end = page.index(">", start) + 1
    close = page.index("</div><!--/search-results-->", open_end)
    page = (page[:open_end]
            + '\n<script src="/search-index.js"></script>\n<script src="/search/search.js"></script>\n'
            + page[close:])
    page = re.sub(r'(<nav id="pagination"[^>]*>).*?(</nav>)',
                  r'\1<ul class="page-numbers" id="f1-search-pages"></ul>\2', page, count=1, flags=re.S)

    os.makedirs(os.path.join(root, "search"), exist_ok=True)
    with open(os.path.join(root, "search", "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    print("search page: search/index.html")


if __name__ == "__main__":
    build_search_page()
