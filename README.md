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
| `sitemap.xml`, `robots.txt` | Written by `tools/build_seo.py`, along with each page's search description, main heading, structured data (`tools/structured_data.py`) and preferred address. Run it after adding or removing a page |
| `google1867bd338ec0598a.html` | Proves to Google Search Console that we own the site — **do not delete** |
| `vercel.json` | Redirects `/author/…` to the homepage, as the live site does |
| `api/form.py`, `forms/forms.js` | Save the three forms' entries to Google Forms — **hand-written** |
| `tools/` | Scripts that refresh the copy (not deployed — see `.vercelignore`) |

## How the copy differs from the live site

- **Indexed:** this is now the live f1wealth.com, so every page has `index, follow`. Only the search
  results page and the duplicate address f1wealth.vercel.app (header in `vercel.json`) are `noindex`.
- **Google Analytics** (`G-T0PGV64YVJ`) is on every page, as on the original site.
- **Search** runs in the browser from `search-index.js`, with WordPress-style matching and ordering.
- **Forms** (Event Speaker, Events, Smart Money Radio) keep their original look but no longer use
  WordPress. `forms/forms.js` checks the answers and sends them to `api/form.py`, which saves them
  to a Google Form owned by the firm's Google account (the one behind the booking pages). Entries and
  email alerts are in that Google Form's Responses tab. If a question or answer option is renamed,
  added or removed in Google Forms, update `FORMS` in `api/form.py` and the page to match, or entries
  will be refused. The Google Forms must stay published.
- **Booking:** every "Schedule / Book a Meeting" link and button opens a booking popup in
  place of the live site's Calendly (`booking/booking.js` and `booking.css`). It offers the
  meeting types listed at the top of `booking/booking.js` and shows the chosen Google Calendar
  booking page inside it. A meeting type with an empty `url` is left out; with only one left,
  the popup goes straight to it. The links point to `BOOKING_URL` in `tools/mirror_pages.py`,
  which also adds the popup to every page, so a refresh keeps it. Without JavaScript the
  links open the booking page in a new tab.
- **YouTube and the phone link** work as on the live site.

> **Do not run `tools/refresh.py`.** It copies from f1wealth.com, which now serves this repository
> instead of WordPress. Edit the pages here directly.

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
