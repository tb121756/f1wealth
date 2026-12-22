/* Sends the site's three forms (Event Speaker, Events, Smart Money Radio) to
 * /api/form, which saves each entry to its Google Form. The markup and styling are
 * the original WordPress ones; this takes over sending from the WordPress scripts
 * by handling the click and submit before they do.
 */
(function () {
  "use strict";

  var FAILED = "Sorry, your information could not be sent. Please try again, or call us at (954) 892-6020.";

  function formOf(target) {
    var f = target && target.closest && target.closest("form[data-site-form]");
    return f || null;
  }

  function note(cls, text) {
    var d = document.createElement("div");
    d.className = cls;
    d.textContent = text;
    return d;
  }

  function clear(form) {
    form.querySelectorAll(".site-form-note").forEach(function (n) { n.remove(); });
    form.querySelectorAll(".gfield_error").forEach(function (f) { f.classList.remove("gfield_error"); });
    form.querySelectorAll("[aria-invalid]").forEach(function (i) { i.removeAttribute("aria-invalid"); });
  }

  function markField(field, text) {
    if (!field || field.classList.contains("gfield_error")) return;
    field.classList.add("gfield_error");
    field.appendChild(note("site-form-note gfield_description validation_message gfield_validation_message", text));
    field.querySelectorAll("input, textarea, select").forEach(function (i) {
      if (i.type !== "checkbox" && !i.value.trim() || i.type === "radio" || i.type === "email") i.setAttribute("aria-invalid", "true");
    });
  }

  function validate(form) {
    form.querySelectorAll(".gfield_contains_required").forEach(function (field) {
      var radios = field.querySelectorAll("input[type=radio]");
      var ok = radios.length
        ? Array.prototype.some.call(radios, function (r) { return r.checked; })
        : Array.prototype.every.call(field.querySelectorAll("input, textarea"), function (i) { return i.value.trim(); });
      if (!ok) { markField(field, "This field is required."); return; }
      var email = field.querySelector("input[type=email]");
      if (email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim())) markField(field, "Please enter a valid email address.");
    });
    var first = form.querySelector(".gfield_error input, .gfield_error textarea");
    if (first) first.focus();
    return !first;
  }

  function fail(form, text) {
    var n = note("site-form-note gfield_description validation_message", text || FAILED);
    n.setAttribute("role", "alert");
    form.appendChild(n);
  }

  function send(form) {
    if (form.dataset.sending) return;
    clear(form);
    if (!validate(form)) return;
    var button = form.querySelector("input[type=submit], button[type=submit]");
    form.dataset.sending = "1";
    if (button) button.disabled = true;

    fetch(form.action, { method: "POST", body: new URLSearchParams(new FormData(form)) })
      .then(function (r) { return r.json(); })
      .then(function (res) {
        if (res.ok) {
          var done = note("gform_confirmation_message", "Thank you. We received your information, and a member of our team will be in touch.");
          done.setAttribute("role", "status");
          done.tabIndex = -1;
          (form.closest(".gform_wrapper") || form).replaceWith(done);
          done.focus({ preventScroll: true });
          done.scrollIntoView({ block: "center" });
          return;
        }
        (res.fields || []).forEach(function (name) {
          var input = form.querySelector('[name="' + name + '"]');
          markField(input && input.closest(".gfield"), "Please check this field.");
        });
        fail(form, res.error);
      })
      .catch(function () { fail(form); })
      .then(function () {
        delete form.dataset.sending;
        if (button) button.disabled = false;
      });
  }

  function stop(e) {
    e.preventDefault();
    e.stopImmediatePropagation();
  }

  // Capture on window, so these run before the WordPress form scripts.
  window.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("input[type=submit], button[type=submit]");
    var form = b && formOf(b);
    if (form) { stop(e); send(form); }
  }, true);
  window.addEventListener("submit", function (e) {
    var form = formOf(e.target);
    if (form) { stop(e); send(form); }
  }, true);
})();
