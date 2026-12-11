/*
 * Site search for the static copy of f1wealth.com.
 *
 * Loaded synchronously inside #search-results (see search/index.html), so the
 * result cards exist before the theme's scripts lay out the page.
 * Matching and ordering follow WordPress's default search: every word must
 * appear in the title, excerpt or content; results are ordered by
 *   1. whole phrase in title, 2. all words in title, 3. any word in title,
 *   4. phrase in excerpt, 5. phrase in content, 6. the rest — then newest first.
 * Ten results per page, like the live site.
 */
(function () {
  var PER_PAGE = 10;
  var index = window.F1_SEARCH_INDEX || [];
  var params = new URLSearchParams(location.search);
  var query = (params.get("s") || "").trim();
  var page = Math.max(1, parseInt(params.get("page") || "1", 10) || 1);
  var container = document.currentScript.parentNode;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function terms(q) {
    // quoted phrases stay together, like WordPress
    var out = [], re = /"([^"]+)"|(\S+)/g, m;
    while ((m = re.exec(q))) out.push((m[1] || m[2]).toLowerCase());
    return out;
  }

  function search(q) {
    var words = terms(q), phrase = q.toLowerCase().replace(/"/g, "");
    if (!words.length) return [];
    var hits = [];
    index.forEach(function (e) {
      var t = e.title.toLowerCase(), x = (e.excerpt || "").toLowerCase(), c = (e.content || "").toLowerCase();
      var all = t + "\n" + x + "\n" + c;
      if (!words.every(function (w) { return all.indexOf(w) !== -1; })) return;
      var rank =
        t.indexOf(phrase) !== -1 ? 1 :
        words.every(function (w) { return t.indexOf(w) !== -1; }) ? 2 :
        words.some(function (w) { return t.indexOf(w) !== -1; }) ? 3 :
        x.indexOf(phrase) !== -1 ? 4 :
        c.indexOf(phrase) !== -1 ? 5 : 6;
      hits.push({ e: e, rank: rank });
    });
    hits.sort(function (a, b) { return a.rank - b.rank || (a.e.date < b.e.date ? 1 : a.e.date > b.e.date ? -1 : 0); });
    return hits.map(function (h) { return h.e; });
  }

  function card(e) {
    var url = esc(e.url), title = esc(e.title);
    if (e.thumb) {
      var t = e.thumb;
      return '<article class="result" data-post-thumb="1"><div class="inner-wrap">' +
        '<a href="' + url + '"><img width="' + t.w + '" height="' + t.h + '" src="' + esc(t.src) + '"' +
        ' class="attachment-full size-full skip-lazy wp-post-image" alt="' + esc(t.alt) + '" title="" decoding="async"' +
        (t.srcset ? ' srcset="' + esc(t.srcset) + '" sizes="(max-width: 1000px) 100vw, 500px"' : "") + " /></a>" +
        '<h2 class="title"><a href="' + url + '" target="_self">' + title + "</a> <span>" + esc(e.type) + "</span></h2>" +
        "</div></article>";
    }
    return '<article class="result" data-post-thumb=""><div class="inner-wrap">' +
      '<h2 class="title"><a href="' + url + '">' + title + "</a> <span>" + esc(e.type) + "</span></h2>" +
      "</div></article>";
  }

  function pageUrl(n) {
    return "/search/?s=" + encodeURIComponent(query) + (n > 1 ? "&page=" + n : "");
  }

  var results = search(query);
  var pages = Math.max(1, Math.ceil(results.length / PER_PAGE));
  page = Math.min(page, pages);

  document.title = (query ? "You searched for " + query : "Search") + " - Financial 1 Wealth";
  var qEl = document.getElementById("f1-search-q");
  if (qEl) qEl.textContent = '"' + query + '"';
  var countEl = document.getElementById("f1-search-count");

  if (!results.length) {
    if (countEl) countEl.remove();
    container.removeAttribute("data-layout");
    container.insertAdjacentHTML("beforeend",
      "<h3>Sorry, no results were found.</h3><p>Please try again with different keywords.</p>" +
      '<form role="search" method="get" class="search-form" action="/search/">' +
      '<input type="text" class="search-field" placeholder="Search..." value="' + esc(query) + '" name="s" title="Search for:" />' +
      '<button type="submit" class="search-widget-btn"><span class="normal icon-salient-search" aria-hidden="true"></span><span class="text">Search</span></button>' +
      "</form>");
  } else {
    if (countEl) countEl.textContent = results.length + (results.length === 1 ? " result found" : " results found");
    container.insertAdjacentHTML("beforeend",
      results.slice((page - 1) * PER_PAGE, page * PER_PAGE).map(card).join(""));
  }

  // pagination sits after this script in the page, so fill it once parsed
  document.addEventListener("DOMContentLoaded", function () {
    var ul = document.getElementById("f1-search-pages");
    if (!ul) return;
    if (pages < 2) { ul.parentNode.parentNode.removeChild(ul.parentNode); return; }
    var html = "";
    if (page > 1) html += '<li><a class="prev page-numbers" href="' + pageUrl(page - 1) + '">Previous</a></li>';
    for (var n = 1; n <= pages; n++) {
      html += n === page
        ? '<li><span aria-current="page" class="page-numbers current">' + n + "</span></li>"
        : '<li><a class="page-numbers" href="' + pageUrl(n) + '">' + n + "</a></li>";
    }
    if (page < pages) html += '<li><a class="next page-numbers" href="' + pageUrl(page + 1) + '">Next</a></li>';
    ul.innerHTML = html;
  });
})();
