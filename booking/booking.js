/* Booking popup: every "book a meeting" link opens this popup instead of a new tab.
 * The popup offers the meeting types below and shows the chosen Google Calendar
 * booking page inside it. A meeting type with no url is not shown, and when only
 * one is left the popup goes straight to its booking page. Without JavaScript the
 * links still open the booking page in a new tab.
 */
(function () {
  "use strict";

  // The link the site's buttons point to (BOOKING_URL in tools/mirror_pages.py).
  var LINK = "https://calendar.app.google/xXEeXtJxPu4QCUWT7";

  var MEETINGS = [
    {
      title: "Client Review",
      text: "Please fill out the following information for your review. We look forward to meeting with you, and assisting with your financial needs.",
      url: "https://calendar.google.com/calendar/appointments/schedules/AcZssZ0YjSYgwwfgyuolyrGUl4QzatMT-dYXvkldh60IE7z3oPUHvscugbm46eG-Qu1AUhB5-na0n3vo?gv=true"
    },
    {
      title: "Complimentary Wealth Preservation Strategy Session",
      text: "Meet with our Team for your complimentary Wealth Preservation Strategy Session.",
      url: "https://calendar.google.com/calendar/appointments/schedules/AcZssZ3GLofU0pPBhGDCgZzGyUiABe56WYsQXeXJxP-L2ez6Q1DgHpUS_PXIPa4-wVhnoCa_M-eCxBWg?gv=true"
    }
  ];

  var LOGO = "/wp-content/uploads/2026/05/F1Wealth_favicon-300x300.webp";

  var meetings = MEETINGS.filter(function (m) { return m.url; });
  var overlay, dialog, body, backBtn, lastFocus;

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function embedUrl(url) {
    // Booking pages show without Google Calendar's own header when gv=true is set.
    if (/calendar\.google\.com\/calendar\/appointments/.test(url) && !/[?&]gv=true/.test(url)) {
      url += (url.indexOf("?") < 0 ? "?" : "&") + "gv=true";
    }
    return url;
  }

  function build() {
    overlay = el("div", "f1b-overlay");
    overlay.hidden = true;
    dialog = el("div", "f1b-dialog");
    dialog.setAttribute("role", "dialog");
    dialog.setAttribute("aria-modal", "true");
    dialog.setAttribute("aria-label", "Schedule a meeting");

    var close = el("button", "f1b-close", "&times;");
    close.type = "button";
    close.setAttribute("aria-label", "Close");
    close.addEventListener("click", hide);

    backBtn = el("button", "f1b-back", "&larr;");
    backBtn.type = "button";
    backBtn.setAttribute("aria-label", "Back to meeting types");
    backBtn.addEventListener("click", showChoices);

    body = el("div", "f1b-body");
    dialog.appendChild(backBtn);
    dialog.appendChild(close);
    dialog.appendChild(body);
    overlay.appendChild(dialog);
    document.body.appendChild(overlay);

    overlay.addEventListener("click", function (e) { if (e.target === overlay) hide(); });
    document.addEventListener("keydown", function (e) {
      if (!overlay.hidden && e.key === "Escape") hide();
    });
  }

  function header(title, text) {
    var h = el("div", "f1b-head");
    var img = el("img", "f1b-logo");
    img.src = LOGO;
    img.alt = "Financial 1 Wealth";
    h.appendChild(img);
    h.appendChild(el("h2", "f1b-title")).textContent = title;
    if (text) h.appendChild(el("p", "f1b-text")).textContent = text;
    return h;
  }

  function showChoices() {
    dialog.classList.remove("f1b-booking");
    backBtn.hidden = true;
    body.innerHTML = "";
    body.appendChild(header("Schedule a Meeting",
      "Welcome to our scheduling page. Please choose the type of meeting you would like."));
    var list = el("div", "f1b-choices");
    meetings.forEach(function (m) {
      var b = el("button", "f1b-choice");
      b.type = "button";
      b.appendChild(el("span", "f1b-choice-title")).textContent = m.title;
      b.appendChild(el("span", "f1b-choice-text")).textContent = m.text;
      b.addEventListener("click", function () { showBooking(m); });
      list.appendChild(b);
    });
    body.appendChild(list);
    var first = list.querySelector("button");
    if (first) first.focus();
  }

  function showBooking(m) {
    dialog.classList.add("f1b-booking");
    backBtn.hidden = meetings.length < 2;
    body.innerHTML = "";
    var bar = el("div", "f1b-bar");
    bar.appendChild(el("span", "f1b-bar-title")).textContent = m.title;
    var open = el("a", "f1b-open", "Open in a new tab");
    open.href = m.url.replace(/[?&]gv=true/, "");
    open.target = "_blank";
    open.rel = "noopener";
    bar.appendChild(open);
    body.appendChild(bar);
    var wrap = el("div", "f1b-frame-wrap");
    wrap.appendChild(el("div", "f1b-loading", "Loading available times&hellip;"));
    var frame = el("iframe", "f1b-frame");
    frame.title = m.title + " booking";
    frame.src = embedUrl(m.url);
    frame.addEventListener("load", function () { wrap.classList.add("f1b-loaded"); });
    wrap.appendChild(frame);
    body.appendChild(wrap);
  }

  function show() {
    if (!overlay) build();
    lastFocus = document.activeElement;
    overlay.hidden = false;
    document.documentElement.classList.add("f1b-open-page");
    if (meetings.length === 1) showBooking(meetings[0]); else showChoices();
    if (meetings.length === 1) dialog.querySelector(".f1b-close").focus();
  }

  function hide() {
    overlay.hidden = true;
    body.innerHTML = "";
    document.documentElement.classList.remove("f1b-open-page");
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function isBookingLink(a) {
    var href = a.getAttribute("href") || "";
    return href.indexOf(LINK) === 0;
  }

  document.addEventListener("click", function (e) {
    if (!meetings.length || e.defaultPrevented || e.button !== 0) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;  // let people open a new tab on purpose
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a || !isBookingLink(a)) return;
    e.preventDefault();
    e.stopPropagation();
    show();
  }, true);
})();
