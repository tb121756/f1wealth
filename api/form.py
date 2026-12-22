"""POST /api/form?id=<1|2|4>

Saves an entry from one of the site's three forms to its Google Form.
Google confirms a saved entry only on its response page, so "ok" is returned
only when that confirmation is found. Entries are never written to the logs.
"""

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler

MAX_BODY = 64 * 1024
MAX_FIELD = 4000
PHONE = "(954) 892-6020"

# id -> Google Form, and site field name -> (Google entry, required, allowed answers or None)
FORMS = {
    "1": {
        "google": "1FAIpQLSd0rRt9JsFefA2semQkfBKa7_G4Ubs1H3njFfovtPe277TtJA",
        "honeypot": "input_99",
        "fields": {
            "input_1.3": ("1324369650", True, None),
            "input_1.6": ("372839976", True, None),
            "input_3": ("578003558", True, None),
            "input_5": ("609543247", True, None),
            "input_6": ("1135080377", True, None),
            "input_7": ("328735673", True, None),
            "input_8": ("1487343757", True, None),
        },
    },
    "2": {
        "google": "1FAIpQLSfiNOlYio6l-q9UgyN5Zint1e30HFZtJrrcDgULEaAowqYoHg",
        "honeypot": "input_13",
        "fields": {
            "input_1.3": ("1880416278", True, None),
            "input_1.6": ("1415214169", True, None),
            "input_3": ("2016327722", True, None),
            "input_12": ("1205153734", True, None),
            "input_11": ("898063762", True, ["1", "2"]),
            "input_10": ("446837432", False, [
                "Taxes and tax planning", "Retirement income planning",
                "Investments and coordination", "Estate and legacy planning",
                "I heard about the seminar on Smart Money Radio",
                "I'd like clarity on my overall financial strategy"]),
            "input_9": ("822993171", False, None),
        },
    },
    "4": {
        "google": "1FAIpQLScRVT7T-Ohrkh8AWs49o588IUR63kr2kZ-MkLVxEeMA8dAdpg",
        "honeypot": "input_14",
        "fields": {
            "input_1.3": ("1073098739", True, None),
            "input_1.6": ("1506288068", True, None),
            "input_3": ("1331668802", True, None),
            "input_13": ("11636910", False, [
                "Smart Money Radio", "Podcast / Streaming Episode",
                "Friend or Referral", "Online Search", "Other (in message)"]),
            "input_10": ("458890110", False, [
                "Questions about taxes", "Retirement income planning",
                "Investment coordination", "Estate or legacy planning",
                "Something I heard on the show",
                "I'd like clarity on my overall strategy"]),
            "input_9": ("1065428902", False, None),
        },
    },
}


def values(data, name):
    """Answers to a field; checkbox groups arrive as input_10.1, input_10.2, ..."""
    out = []
    for key, vals in data.items():
        if key == name or (name == "input_10" and key.startswith("input_10.")):
            out += [v.replace("\u2019", "'").strip()[:MAX_FIELD] for v in vals]
    return [v for v in out if v]


def build(form, data):
    """Return (Google Form fields, names of missing or invalid site fields)."""
    bad, fields = [], []
    email = (values(data, "input_4") or [""])[0]
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        bad.append("input_4")
    fields.append(("emailAddress", email))
    for name, (entry, required, allowed) in form["fields"].items():
        vals = values(data, name)
        if allowed is not None:
            vals = [v for v in vals if v in allowed]
        if required and not vals:
            bad.append(name)
        fields += [("entry." + entry, v) for v in vals]
    return fields + [("fvv", "1"), ("pageHistory", "0")], bad


def send(form, fields):
    url = "https://docs.google.com/forms/d/e/%s/formResponse" % form["google"]
    req = urllib.request.Request(url, urllib.parse.urlencode(fields).encode(), {
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "Mozilla/5.0 (compatible; f1wealth-forms/1.0)",
        "Accept-Language": "en-US",
    })
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            page = r.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as e:
        print("Google Forms request failed:", type(e).__name__, getattr(e, "code", ""))
        return False
    ok = "Your response has been recorded" in page
    if not ok:
        print("Google Forms did not confirm the entry")
    return ok


class handler(BaseHTTPRequestHandler):
    def reply(self, status, **body):
        out = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        self.reply(405, ok=False, error="Method not allowed")

    def do_POST(self):
        query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        form = FORMS.get((query.get("id") or [""])[0])
        if not form:
            return self.reply(400, ok=False, error="Unknown form")
        origin = self.headers.get("Origin")
        hosts = (self.headers.get("Host"), self.headers.get("X-Forwarded-Host"))
        if origin and urllib.parse.urlparse(origin).netloc not in hosts:
            return self.reply(403, ok=False, error="Not allowed")
        try:
            size = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            size = 0
        if not 0 < size <= MAX_BODY:
            return self.reply(413 if size > MAX_BODY else 400, ok=False, error="Bad request")
        data = urllib.parse.parse_qs(self.rfile.read(size).decode("utf-8", "replace"))
        if values(data, form["honeypot"]):
            return self.reply(200, ok=True)  # a bot filled the hidden field: drop it quietly
        fields, bad = build(form, data)
        if bad:
            return self.reply(422, ok=False, fields=bad,
                              error="Please complete the highlighted fields.")
        if not send(form, fields):
            return self.reply(502, ok=False, error="Sorry, your information could not be sent. "
                              "Please try again, or call us at %s." % PHONE)
        self.reply(200, ok=True)
