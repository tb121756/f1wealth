// POST /api/gf-submit?form=<id>
//
// Relays a Gravity Forms submission from the copy to the same page on the live
// WordPress site, so entries and email notifications work exactly as before.
// The forms keep their original AJAX mode: Gravity Forms posts into a hidden
// iframe and reads the response from it, which only works same-origin, so the
// live response is returned from here (the copy's own domain).
// Only the three known forms are relayed.

const { SITE, FORMS, UA, readBody, clientIp } = require("./_forms");

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") {
    res.statusCode = 405;
    return res.end("Method not allowed");
  }
  const formId = new URL(req.url, "http://x").searchParams.get("form");
  const page = FORMS[formId];
  if (!page) {
    res.statusCode = 400;
    return res.end("Unknown form");
  }
  const type = req.headers["content-type"] || "";
  if (!/^multipart\/form-data|^application\/x-www-form-urlencoded/.test(type)) {
    res.statusCode = 415;
    return res.end("Unsupported content type");
  }

  let body;
  try {
    body = await readBody(req);
  } catch {
    res.statusCode = 413;
    return res.end("Too large");
  }
  // must actually be a submission of this form
  if (!body.includes(Buffer.from(`gform_submit`)) || !body.includes(Buffer.from(String(formId)))) {
    res.statusCode = 400;
    return res.end("Not a form submission");
  }

  try {
    const r = await fetch(SITE + page, {
      method: "POST",
      headers: {
        "Content-Type": type,
        "User-Agent": req.headers["user-agent"] || UA,
        "X-Forwarded-For": clientIp(req),
        Referer: SITE + page,
        Origin: SITE,
      },
      body,
      redirect: "manual",
    });
    const html = await r.text();
    res.statusCode = r.status >= 300 && r.status < 400 ? 200 : r.status;
    res.setHeader("Content-Type", r.headers.get("content-type") || "text/html; charset=utf-8");
    return res.end(html);
  } catch (e) {
    res.statusCode = 502;
    res.setHeader("Content-Type", "text/html; charset=utf-8");
    return res.end("<!DOCTYPE html><html><body class='GF_AJAX_POSTBACK'><div class='gform_validation_errors'>" +
      "Sorry, the form could not be sent right now. Please call (954) 892-6020 or try again later.</div></body></html>");
  }
};
