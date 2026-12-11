# f1wealth — static copy of f1wealth.com

A static copy of the Financial 1 Wealth WordPress site (<https://f1wealth.com>),
deployed on Vercel at <https://f1wealth.vercel.app>. Every push to `main` deploys.

## What's in it

| Path | What it is |
|---|---|
| `index.html`, `<page-slug>/index.html`, `2025/…`, `2026/…`, `category/…` | The copied pages, posts and category archives |
| `wp-content/`, `wp-includes/` | Their CSS, JavaScript, fonts and images, at the original WordPress paths |
| `search/index.html` | Search results page (built from the live results page) |
| `search/search.js` | Runs the search in the browser — **hand-written, not generated** |
| `search-index.js` | Text of every page and post, used by the search |
| `vercel.json` | Redirects `/author/…` to the homepage, as the live site does |
| `tools/` | Scripts that refresh the copy (not deployed — see `.vercelignore`) |

## How the copy differs from the live site

- **Not indexed:** every page has `noindex, nofollow`, so search engines don't list it as a duplicate.
- **No Google Analytics**, so visits don't count as live-site traffic.
- **Search** runs in the browser from `search-index.js`, with WordPress-style matching and ordering.
- **Forms** (Gravity Forms on Smart Money Radio, Events and Event Speaker) submit to the live
  WordPress site, because Vercel can't receive them. They haven't been test-submitted.
- **Calendly, YouTube and the phone link** work as on the live site.

## Updating the copy after the live site changes

Requires only Python 3 (no packages).

```bash
python3 tools/refresh.py
```

This re-copies every page, post and category, rebuilds the search index and the
search page. Then check `git status` / `git diff`, commit and push.

Notes:
- Page links between copied pages become local; anything not copied still links to f1wealth.com.
- WordPress regenerates some element IDs on every request, so a refresh shows small
  diffs in pages even when nothing changed.
- If a new Gravity Forms script turns up missing in the browser console, add it to
  `EXTRA_ASSETS` in `tools/mirror_pages.py` (those scripts are loaded on demand, so the
  HTML doesn't mention them).
