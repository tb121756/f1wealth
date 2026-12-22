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
| `api/` | Vercel functions that relay the forms to the live site — **hand-written** |
| `tools/` | Scripts that refresh the copy (not deployed — see `.vercelignore`) |

## How the copy differs from the live site

- **Indexed:** this is now the live f1wealth.com, so every page has `index, follow`. Only the search
  results page and the duplicate address f1wealth.vercel.app (header in `vercel.json`) are `noindex`.
- **Google Analytics** (`G-T0PGV64YVJ`) is on every page, as on the original site.
- **Search** runs in the browser from `search-index.js`, with WordPress-style matching and ordering.
- **Forms** (Gravity Forms on Smart Money Radio, Events and Event Speaker) are relayed to the
  live WordPress site by two Vercel functions, so entries and notification emails work as before
  and the confirmation shows on the copy:
  - `api/gf-submit.js` passes the submission to the form's page on f1wealth.com and returns
    WordPress's response (the forms keep their original in-page AJAX mode);
  - `api/gf-token.js` fetches a fresh Gravity Forms Zero Spam token, which the browser can't
    get from the live site directly (no cross-site access), so the copied 7-day token is never relied on.
  Only form ids 1, 2 and 4 are relayed (see `api/_forms.js`). Entries record Vercel's server
  address as the submitter IP; the visitor's address is passed in `X-Forwarded-For`.
- **Booking:** every "Schedule / Book a Meeting" link and button opens a booking popup in
  place of the live site's Calendly (`booking/booking.js` and `booking.css`). It offers the
  meeting types listed at the top of `booking/booking.js` and shows the chosen Google Calendar
  booking page inside it. A meeting type with an empty `url` is left out; with only one left,
  the popup goes straight to it. The links point to `BOOKING_URL` in `tools/mirror_pages.py`,
  which also adds the popup to every page, so a refresh keeps it. Without JavaScript the
  links open the booking page in a new tab.
- **YouTube and the phone link** work as on the live site.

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
