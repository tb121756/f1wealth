"""Facts about the firm for search engines and AI tools (schema.org structured data).

Used by build_seo.py. Every fact here also appears on the page that carries it: change both together.
Left out on purpose: testimonials, ratings, performance or fee claims, and the Boca Raton office
(the site gives no street address for it).
"""

import html
import json
import re

SITE = "https://www.f1wealth.com"
S = "-financial-1-wealth-retire-with-confidence/"
ORG = {"@id": SITE + "/#organization"}

LOGO = "/wp-content/uploads/2025/12/Financial-1-Wealth-LOGO-TAGLINE_2026.webp"
EMAIL = "info@f1wealth.com"
FOUNDED = "2001"
FOUNDER = "/about-tatyana-bunich" + S

# Page -> office
OFFICES = {
    "/contact-maryland-office" + S: {
        "phone": "+1-410-908-9293",
        "street": "8850 Columbia 100 Parkway, Suite 403", "city": "Columbia", "state": "MD", "zip": "21045",
        "map": "https://www.google.com/maps/place/8850%20Columbia%20100%20Parkway%20Suite%20403%20Columbia%2C%20MD%2021045"},
    "/contact-florida-office" + S: {
        "phone": "+1-954-892-6020",
        "street": "19495 Biscayne Blvd., Suite 410", "city": "Aventura", "state": "FL", "zip": "33180",
        "map": "https://maps.app.goo.gl/h8mZ5J6iVgiEZoXg9"},
}
HOURS = {"days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "10:00", "closes": "17:00"}

# Page -> (name, letters after the name, job title, photo)
PHOTOS = "/wp-content/uploads/2026/05/"
PEOPLE = {
    "/about-tatyana-bunich" + S: ("Tatyana Bunich", "CEP, RFC", "President & Founder", "Tatyana-Bunich-300x300.png"),
    "/about-brian-spern" + S: ("Brian M. Spern", "Esq.", "Senior Estate, Business & Wealth Planning Attorney", "Brian-Spern-300x300.png"),
    "/about-jeffrey-linker" + S: ("Jeffrey Linker", "CPA", "Director of Tax Services", "Jeffrey-Linker-300x300.png"),
    "/about-sammy-spern" + S: ("Sammy Spern", "", "Director of Tax & Client Services", "Sammy-Spern-300x300.jpg"),
    "/about-staci-henderson" + S: ("Staci Henderson", "", "Chief Operating Officer (COO)", "Stacey-Henderson-300x300.png"),
    "/about-elana-spern" + S: ("Elana Spern", "", "Director of Operations & Marketing", "Elana-Spern-300x300.png"),
    "/about-malinda-trapp" + S: ("Malinda Trapp", "", "Director of Client Services", "Malinda-Trapp-300x300.png"),
}

# Page -> service name
SERVICES = {
    "/tax-efficient-investing" + S: "Tax Efficient Investing",
    "/investment-management" + S: "Investment Management",
    "/retirement-planning" + S: "Retirement Planning",
    "/estate-planning" + S: "Estate Planning",
    "/federal-employees-benefits" + S: "Federal Employees Benefits",
}

ABOUT = "/about-us" + S
BOOK = "/strategic-wealth" + S
RADIO = "/smart-money-radio" + S


def person(page, full=False):
    name, letters, job, photo = PEOPLE[page]
    p = {"@type": "Person", "@id": SITE + page + "#person", "name": name, "url": SITE + page}
    if full:
        if letters:
            p["honorificSuffix"] = letters
        p.update(jobTitle=job, image=SITE + PHOTOS + photo, worksFor=ORG)
    return p


def office(page):
    o = OFFICES[page]
    return {
        "@type": "FinancialService", "@id": SITE + page + "#office", "name": "Financial 1 Wealth",
        "url": SITE + page, "parentOrganization": ORG, "image": SITE + LOGO,
        "telephone": o["phone"], "email": EMAIL,
        "address": {"@type": "PostalAddress", "streetAddress": o["street"], "addressLocality": o["city"],
                    "addressRegion": o["state"], "postalCode": o["zip"], "addressCountry": "US"},
        "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": HOURS["days"],
                                      "opens": HOURS["opens"], "closes": HOURS["closes"]},
        "hasMap": o["map"],
    }


def extras(page, description):
    """The added items for one page. The first one is what the page is mainly about."""
    if page == "/":
        return [office(p) for p in OFFICES]
    if page in OFFICES:
        return [office(page)]
    if page in PEOPLE:
        return [person(page, True)]
    if page == ABOUT:
        return [person(p, True) for p in PEOPLE]
    if page in SERVICES:
        return [{"@type": "Service", "@id": SITE + page + "#service", "name": SERVICES[page],
                 "serviceType": SERVICES[page], "url": SITE + page, "provider": ORG}]
    if page == BOOK:
        return [{"@type": "Book", "@id": SITE + page + "#book", "name": "Strategic Wealth", "url": SITE + page,
                 "author": [person("/about-tatyana-bunich" + S), person("/about-sammy-spern" + S)],
                 "sameAs": "https://www.amazon.com/Strategic-Wealth-Investment-Decreasing-Liability/dp/B0DHQNQT5Y/"}]
    if page == RADIO:
        return [{"@type": "RadioSeries", "@id": SITE + page + "#show", "name": "Smart Money Radio", "url": SITE + page,
                 "description": description, "contributor": person("/about-tatyana-bunich" + S), "inLanguage": "en-US"}]
    return []


def absolute(x, key=""):
    """Use the preferred site address everywhere, full image addresses, and plain text instead of &amp;."""
    if isinstance(x, dict):
        return {k: absolute(v, k) for k, v in x.items()}
    if isinstance(x, list):
        return [absolute(v, key) for v in x]
    if isinstance(x, str):
        x = re.sub(r"^https://f1wealth\.com(?=/|$)", SITE, x)
        return SITE + x if x.startswith("/wp-content/") else html.unescape(x)
    return x


def update(page, head, description):
    """Rewrite the page's structured data. Safe to run again."""
    m = re.search(r'(<script type="application/ld\+json" class="yoast-schema-graph">)(.*?)(</script>)', head, re.S)
    if not m:
        raise SystemExit("%s: no structured data block" % page)
    data = absolute(json.loads(m.group(2)))
    new = extras(page, description)
    ours = {i["@id"] for i in new}
    # The theme listed the firm itself as a "person" who wrote the articles; the firm is the author.
    graph = [i for i in data["@graph"] if i.get("@id") not in ours
             and not (i["@type"] == "Person" and i["name"] == "Financial 1 Wealth")]
    for i in graph:
        if i["@type"] == "Article":
            i["author"] = ORG
        elif i["@type"] == "WebSite":
            i["potentialAction"][0]["target"]["urlTemplate"] = SITE + "/search/?s={search_term_string}"
        elif i["@type"] == "Organization":
            i.update(email=EMAIL, foundingDate=FOUNDED, founder=person(FOUNDER),
                     contactPoint=[{"@type": "ContactPoint", "contactType": "customer service", "telephone": o["phone"]}
                                   for o in OFFICES.values()])
        elif i["@type"] in ("WebPage", "ContactPage", "ProfilePage", "AboutPage") and new and page != "/":
            if page in OFFICES:
                i["@type"] = "ContactPage"
            elif page in PEOPLE:
                i["@type"] = "ProfilePage"
            elif page == ABOUT:
                i["@type"] = "AboutPage"
            if page != ABOUT:
                i["mainEntity"] = {"@id": new[0]["@id"]}
    data["@graph"] = graph + new
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return head[:m.start(2)] + text + head[m.end(2):]
