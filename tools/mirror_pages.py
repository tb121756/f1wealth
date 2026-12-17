"""Copy pages of the live WordPress site into this static site.

    python3 tools/mirror_pages.py <url> [<url> ...]      # usually run via tools/refresh.py

For each page URL:
- the HTML is saved as <path>/index.html in the project root;
- same-site assets (CSS, JS, images, fonts, including those referenced from CSS)
  are saved at their original /wp-content/... and /wp-includes/... paths and
  referenced root-relative;
- links to other copied pages become root-relative, so navigation stays on the
  copy; links to anything else keep pointing at the live site;
- Google Analytics is removed and robots is set to noindex, nofollow;
- search boxes submit to the copy's own /search/ page;
- Gravity Forms submit to the same page on the live site (Vercel can't receive them);
- Calendly links and buttons go to the Google Calendar booking page (BOOKING_URL),
  which opens in the copy's booking popup (booking/booking.js).
"""
import os
import re
import sys
import urllib.parse
import urllib.request
import concurrent.futures as cf

SITE = "https://f1wealth.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Where "Schedule a Meeting" / "Book a Meeting" buttons go (Google Calendar booking page;
# the live site uses Calendly).
BOOKING_URL = "https://calendar.app.google/xXEeXtJxPu4QCUWT7"
BOOKING_ASSETS = ('<link rel="stylesheet" href="/booking/booking.css" />'
                  '<script src="/booking/booking.js" defer></script>')
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/131 Safari/537.36"

ASSET_RE = re.compile(r"""(?:https?:)?(?:\\?/\\?/)(?:www\.)?f1wealth\.com((?:\\?/)wp-(?:content|includes)(?:\\?/)[^\s'"()<>,]+)""")
ROOT_ASSET_RE = re.compile(r"""['"(\s](/wp-(?:content|includes)/[^\s'"()<>,*]+)""")
CSS_URL_RE = re.compile(r"""url\(\s*['"]?([^'")]+)['"]?\s*\)""")
HREF_RE = re.compile(r"""(href=)(['"])(https?://(?:www\.)?f1wealth\.com)(/[^'"#?]*)?([^'"]*)\2""")
GA_RE = re.compile(r"""<script async src="https://www\.googletagmanager\.com/gtag/js\?id=G-[A-Z0-9]+"></script>\s*<script>(?:(?!</script>).)*?gtag\('config'(?:(?!</script>).)*</script>""", re.S)
ROBOTS_RE = re.compile(r"""<meta name=['"]robots['"][^>]*>""")

# Binary files not re-downloaded when the copy already has them.
KEEP_IF_PRESENT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico",
                   ".woff", ".woff2", ".ttf", ".eot", ".otf")

# Not copied, but handled on the copy (vercel.json redirects them), so links stay local.
LOCAL_PREFIXES = ("/author/",)

# Loaded on demand by Gravity Forms' JavaScript, so never referenced in the HTML.
EXTRA_ASSETS = [
    "/wp-content/plugins/gravityforms/assets/js/dist/gform-input-mask.4effd6b2152e96808e92.min.js",
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()


def clean(path):
    """Asset reference -> plain root-relative file path."""
    path = path.replace("\\/", "/")
    return urllib.parse.unquote(path.split("?")[0].split("#")[0])


def localize_assets(html):
    """Point same-site asset URLs at the copy (keeping JSON-escaped slashes escaped)."""
    def repl(m):
        p = clean(m.group(1))
        return p.replace("/", "\\/") if "\\/" in m.group(1) else p
    return ASSET_RE.sub(repl, html)


def asset_refs(html):
    return {m.group(1) for m in ASSET_RE.finditer(html)} | set(ROOT_ASSET_RE.findall(html))


class AssetDownloader:
    def __init__(self, root):
        self.root = root
        self.done = {}

    def get(self, path):
        lp = clean(path)
        if lp in self.done or "*" in lp or lp.endswith("/") or "." not in os.path.basename(lp):
            return
        self.done[lp] = None
        dest = os.path.join(self.root, lp.lstrip("/"))
        if os.path.exists(dest) and lp.lower().endswith(KEEP_IF_PRESENT):
            # the live CDN re-encodes images on the fly, so re-downloading only adds noise;
            # WordPress gives new uploads new file names, so they are still picked up
            self.done[lp] = True
            return
        try:
            data = fetch(SITE + urllib.parse.quote(lp))
        except Exception as e:
            print("  missing on live site:", lp, f"({e})")
            self.done[lp] = False
            return
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
        self.done[lp] = True
        if lp.endswith(".css"):
            self._css(lp, dest)

    def _css(self, lp, dest):
        text = open(dest, encoding="utf-8", errors="replace").read()
        refs = set()

        def fix(m):
            u = m.group(1).strip()
            if u.startswith(("data:", "#")):
                return m.group(0)
            p = urllib.parse.urlparse(urllib.parse.urljoin(SITE + lp, u))
            if p.netloc.replace("www.", "") == "f1wealth.com":
                refs.add(p.path)
                return "url('" + urllib.parse.unquote(p.path) + ("#" + p.fragment if p.fragment else "") + "')"
            return m.group(0)

        text = CSS_URL_RE.sub(fix, text)
        text = ASSET_RE.sub(lambda m: clean(m.group(1)), text)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(text)
        for r in refs:
            self.get(r)

    def get_all(self, paths):
        with cf.ThreadPoolExecutor(12) as ex:
            list(ex.map(self.get, sorted(paths)))

    @property
    def saved(self):
        return sum(1 for v in self.done.values() if v)


CALENDLY_URL_RE = re.compile(r"""https://calendly\.com/complementary-wealth-preservation-strategy-session/?(?:\?hide_gdpr_banner=1)?""")
# "Calendly Embedder" plugin buttons: <a href="#" id="wpcalel-calendly-link-N" ... data-wpcalel-*="..." >
CALENDLY_BUTTON_RE = re.compile(r"""<a href="#" id="wpcalel-calendly-link-(\d+)"([^>]*)>""")
WPCALEL_ATTR_RE = re.compile(r"""\s*data-wpcalel-[a-z-]+="[^"]*"\s*""")
CALENDLY_ASSETS_RE = re.compile(
    r"""<link rel='stylesheet' id='wpcalel-calendly-css'[^>]*>\s*"""
    r"""|<script id="wpcalel-calendly-(?:js|handler-js)"[^>]*></script>\s*"""
    r"""|<script id="wpcalel-calendly-handler-js-extra">.*?</script>\s*""", re.S)


def booking_fixes(html):
    """Send every "book a meeting" link and button to the Google Calendar booking page."""
    def button(m):
        rest = WPCALEL_ATTR_RE.sub("\n", m.group(2)).rstrip()
        return f'<a href="{BOOKING_URL}" target="_blank" rel="noopener" id="booking-link-{m.group(1)}"{rest}>'
    html = CALENDLY_BUTTON_RE.sub(button, html)
    html = CALENDLY_URL_RE.sub(BOOKING_URL, html)
    html = CALENDLY_ASSETS_RE.sub("", html)
    # The booking links open the copy's booking popup (booking/booking.js)
    if BOOKING_ASSETS not in html:
        html = html.replace("</head>", BOOKING_ASSETS + "\n</head>", 1)
    return html.replace("<!-- UseStrict's Calendly Embedder - Calendly link widget start -->", "<!-- booking button start -->") \
               .replace("<!-- UseStrict's Calendly Embedder - Calendly link widget end -->", "<!-- booking button end -->")


def static_fixes(html):
    """Changes every copied page needs to work as a static copy."""
    html = booking_fixes(html)
    # The team section (About Us and the bio pages) has its own photo of Tatyana
    html = html.replace('src="/wp-content/uploads/2026/05/Tatyana-Bunich-300x300.png" title="Tatyana Bunich"',
                        'src="/wp-content/uploads/2026/05/Tatyana-Bunich-team-300x300.png" title="Tatyana Bunich"')
    html = GA_RE.sub("", html)
    html = ROBOTS_RE.sub("<meta name='robots' content='noindex, nofollow' />", html, count=1)
    html = html.replace('role="search" action="https://f1wealth.com/"', 'role="search" action="/search/"')
    # Gravity Forms: submit through the copy's /api/gf-submit relay (api/gf-submit.js),
    # keeping the forms' original in-page AJAX mode
    html = re.sub(r"(<form method='post' enctype='multipart/form-data' target='gform_ajax_frame_(\d+)' id='gform_\d+'\s+action=')[^']*'",
                  lambda m: f"{m.group(1)}/api/gf-submit?form={m.group(2)}#gf_{m.group(2)}'", html)
    # Zero Spam tokens come from the copy's /api/gf-token relay (api/gf-token.js)
    html = html.replace('"ajaxUrl":"https:\\/\\/f1wealth.com\\/wp-admin\\/admin-ajax.php"', '"ajaxUrl":"\\/api\\/gf-token"')
    return html


def mirror(urls, root=ROOT):
    page_paths = {urllib.parse.urlparse(u).path or "/" for u in urls}
    pages = {}
    for u in urls:
        try:
            pages[u] = fetch(u).decode("utf-8")
        except Exception as e:
            print("  FAILED page:", u, f"({e})")

    assets = set(EXTRA_ASSETS)
    for html in pages.values():
        assets |= asset_refs(html)
    dl = AssetDownloader(root)
    dl.get_all(assets)

    def fix_href(m):
        attr, q, _origin, path, rest = m.groups()
        path = path or "/"
        if path in page_paths or (path + "/") in page_paths or path.startswith(LOCAL_PREFIXES):
            return f"{attr}{q}{path}{rest}{q}"
        return m.group(0)

    for u, html in pages.items():
        html = localize_assets(html)
        html = HREF_RE.sub(fix_href, html)
        html = static_fixes(html)
        dest = os.path.join(root, urllib.parse.urlparse(u).path.strip("/"), "index.html")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(html)
    print(f"pages saved: {len(pages)}/{len(urls)}, assets saved: {dl.saved}")
    return len(pages) == len(urls)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(0 if mirror(sys.argv[1:]) else 1)
