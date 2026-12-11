// POST /api/gf-token  (form field: form_id)
//
// The Gravity Forms Zero Spam plugin asks admin-ajax.php for a fresh anti-spam
// token on every submit. The live site doesn't allow cross-site requests, so from
// the copy that request fails and the plugin falls back to the token baked into
// the copied page, which expires after 7 days. This function fetches a fresh token
// server-side instead. The copied pages point gfZeroSpamConfig.ajaxUrl here.

const { SITE, FORMS, UA, readBody, clientIp } = require("./_forms");

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") {
    res.statusCode = 405;
    return res.end("Method not allowed");
  }
  let body;
  try {
    body = (await readBody(req)).toString("utf8");
  } catch {
    res.statusCode = 413;
    return res.end("Too large");
  }
  // FormData (multipart) or urlencoded: just pick out form_id
  const m = body.match(/name="form_id"\r?\n\r?\n(\d+)/) || body.match(/(?:^|&)form_id=(\d+)/);
  const formId = m && m[1];
  if (!formId || !FORMS[formId]) {
    res.statusCode = 400;
    return res.end("Unknown form");
  }

  try {
    const r = await fetch(`${SITE}/wp-admin/admin-ajax.php`, {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": UA,
        "X-Forwarded-For": clientIp(req),
        Referer: SITE + FORMS[formId],
      },
      body: new URLSearchParams({ action: "gf_zero_spam_token", form_id: formId }).toString(),
    });
    const text = await r.text();
    res.statusCode = r.ok ? 200 : 502;
    res.setHeader("Content-Type", "application/json; charset=utf-8");
    return res.end(text);
  } catch (e) {
    res.statusCode = 502;
    return res.end(JSON.stringify({ error: "live site unreachable" }));
  }
};
