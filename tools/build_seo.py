#!/usr/bin/env python3
"""Write search descriptions, main headings, structured data, preferred addresses, sitemap.xml and robots.txt.

Edit DESCRIPTIONS and run `python3 tools/build_seo.py` after changing or adding a page.
Safe to run again: it replaces what it wrote before. Python 3 only, no packages.
"""

import html
import re
from pathlib import Path

import structured_data

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.f1wealth.com"
S = "-financial-1-wealth-retire-with-confidence/"

# Page -> search description (aim for 160 characters or fewer). The homepage keeps its original one.
DESCRIPTIONS = {
    "/2025/11/do-you-know-the-connection-between-income-and-medicare-costs/":
        "Withdrawals from traditional 401(k)s and IRAs can raise your Medicare premiums. See how income affects Medicare costs and which strategies may help.",
    "/2025/12/whats-the-difference-between-a-traditional-ira-and-a-roth-ira/":
        "Traditional or Roth IRA? Learn how the two retirement accounts differ and what to consider when saving for retirement outside a workplace plan.",
    "/2026/01/will-your-nest-egg-withstand-inflation-and-market-volatility/":
        "Inflation and market swings can test any retirement plan. Learn what to review to see whether your savings are managed with both in mind.",
    "/about-brian-spern" + S:
        "Meet Brian M. Spern, Esq., Senior Estate, Business & Wealth Planning Attorney at Financial 1 Wealth, with a background in law and public accounting.",
    "/about-elana-spern" + S:
        "Meet Elana Spern, Director of Operations & Marketing at Financial 1 Wealth, who leads the firm's operations, client communications and marketing.",
    "/about-jeffrey-linker" + S:
        "Meet Jeffrey Linker, CPA, Director of Tax Services at Financial 1 Wealth, with more than 45 years of experience in accounting and taxation.",
    "/about-malinda-trapp" + S:
        "Meet Malinda Trapp, Director of Client Services at Financial 1 Wealth, with over a decade of experience in the financial services industry.",
    "/about-sammy-spern" + S:
        "Meet Sammy Spern, Director of Tax & Client Services at Financial 1 Wealth, who helps clients understand financial planning and tax strategy.",
    "/about-staci-henderson" + S:
        "Meet Staci Henderson, Chief Operating Officer of Financial 1 Wealth, with more than 20 years of experience across accounting and healthcare.",
    "/about-tatyana-bunich" + S:
        "Meet Tatyana Bunich, President & Founder of Financial 1 Wealth, a financial advisor with more than 35 years of experience in financial services.",
    "/about-us" + S:
        "Financial 1 Wealth is an independent, fiduciary financial advisory firm. Meet the team behind our approach to financial planning and investments.",
    "/category/financial-planning/":
        "Financial planning articles from Financial 1 Wealth, including how traditional and Roth IRAs compare when you are saving for retirement.",
    "/category/medicare/":
        "Medicare articles from Financial 1 Wealth, including how your retirement income can affect the premiums you pay.",
    "/category/retirement/":
        "Retirement articles from Financial 1 Wealth, including how to prepare your savings for inflation and market volatility.",
    "/client-success-stories" + S:
        "Read testimonials from current Financial 1 Wealth clients about their experience with our team. Individual experiences may differ.",
    "/contact-florida-office" + S:
        "Looking for a financial advisor in Miami or Boca Raton? Contact Financial 1 Wealth in South Florida at 954-892-6020. In-office, phone or Zoom.",
    "/contact-maryland-office" + S:
        "Financial 1 Wealth’s main office in Columbia, MD serves Howard County and nearby areas. Retirement, investment, tax and estate planning. Call 410-908-9293.",
    "/estate-planning" + S:
        "Estate planning with attorneys on staff, or alongside your own: wills, trusts, powers of attorney, special needs, charitable and legacy planning.",
    "/event-speaker" + S:
        "Invite Tatyana Bunich, President & Founder of Financial 1 Wealth, to speak to your organization about taxes, retirement, investments and wealth.",
    "/events" + S:
        "Educational dinner seminars in South Florida led by Tatyana Bunich. No product pitches and no obligation. Ask about upcoming seminars.",
    "/federal-employees-benefits" + S:
        "Help for federal employees with pensions, TSP, Social Security, and health and life insurance choices. Request a personalized strategy session.",
    "/financial-services" + S:
        "Wealth management, retirement, tax and estate planning, and family office services for clients across the U.S., with offices in Florida and Maryland.",
    "/in-the-media" + S:
        "See articles and media features where the Financial 1 Wealth team shares insights on tax planning, investments, retirement and family legacy.",
    "/investment-management" + S:
        "Independent investment management as part of a full financial plan, including tax loss harvesting, for individuals, families, retirees and high earners.",
    "/retirement-planning" + S:
        "Retirement planning for pre-retirees and retirees: lifetime income, 401(k) rollovers, tax planning, Roth conversions and required distributions.",
    "/smart-money-radio" + S:
        "Smart Money Radio with Tatyana Bunich airs Sundays, 11 AM to 12 PM ET, on WIOD-AM 610. Listen to episodes on taxes, investments and retirement.",
    "/strategic-wealth" + S:
        "Strategic Wealth, a book by Tatyana Bunich and Sammy Spern, looks at how taxes, investments, retirement and estate planning work together.",
    "/tax-efficient-investing" + S:
        "Tax-efficient investing with CPAs and accountants on staff, or working with yours. Plan for this year's taxes and your future tax burden.",
    "/videos-blog" + S:
        "Watch videos and read articles from Financial 1 Wealth on retirement income, taxes, Medicare, inflation and common financial blind spots.",
    "/who-we-serve" + S:
        "Financial 1 Wealth serves pre-retirees, retirees, business owners, executives, federal employees, athletes, entertainers and foundations.",
}

# Page -> (title in Google and the browser tab, main heading, or None to keep the heading).
TITLES = {
    "/contact-maryland-office" + S:
        ("Financial Advisor in Columbia, Maryland | Financial 1 Wealth", "Financial Advisor in Columbia, Maryland"),
    "/": ("Financial Advisors in Maryland and South Florida | Financial 1 Wealth", None),
    "/2025/11/do-you-know-the-connection-between-income-and-medicare-costs/": ("How Income Affects Your Medicare Costs | Financial 1 Wealth", None),
    "/2025/12/whats-the-difference-between-a-traditional-ira-and-a-roth-ira/": ("Traditional IRA vs. Roth IRA | Financial 1 Wealth", None),
    "/2026/01/will-your-nest-egg-withstand-inflation-and-market-volatility/": ("Inflation and Your Retirement Savings | Financial 1 Wealth", None),
    "/about-brian-spern" + S: ("Brian Spern, Estate Planning Attorney | Financial 1 Wealth", None),
    "/about-elana-spern" + S: ("Elana Spern, Director of Operations | Financial 1 Wealth", None),
    "/about-jeffrey-linker" + S: ("Jeffrey Linker, CPA | Financial 1 Wealth", None),
    "/about-malinda-trapp" + S: ("Malinda Trapp, Client Services | Financial 1 Wealth", None),
    "/about-sammy-spern" + S: ("Sammy Spern, Tax & Client Services | Financial 1 Wealth", None),
    "/about-staci-henderson" + S: ("Staci Henderson, COO | Financial 1 Wealth", None),
    "/about-tatyana-bunich" + S: ("Tatyana Bunich, Financial Advisor | Financial 1 Wealth", None),
    "/about-us" + S: ("About Our Financial Advisory Team | Financial 1 Wealth", None),
    "/client-success-stories" + S: ("Client Success Stories | Financial 1 Wealth", None),
    "/contact-florida-office" + S: ("Financial Advisor in Aventura & Miami, FL | Financial 1 Wealth", None),
    "/estate-planning" + S: ("Estate Planning Services | Financial 1 Wealth", None),
    "/event-speaker" + S: ("Financial Event Speaker Tatyana Bunich | Financial 1 Wealth", None),
    "/events" + S: ("Retirement Dinner Seminars, South Florida | Financial 1 Wealth", None),
    "/federal-employees-benefits" + S: ("Federal Employee Retirement Planning | Financial 1 Wealth", None),
    "/financial-services" + S: ("Wealth Management & Financial Services | Financial 1 Wealth", None),
    "/in-the-media" + S: ("In the Media | Financial 1 Wealth", None),
    "/investment-management" + S: ("Investment Management Services | Financial 1 Wealth", None),
    "/retirement-planning" + S: ("Retirement Planning Services | Financial 1 Wealth", None),
    "/smart-money-radio" + S: ("Smart Money Radio, WIOD 610 AM | Financial 1 Wealth", None),
    "/strategic-wealth" + S: ("Strategic Wealth, the Book | Financial 1 Wealth", None),
    "/tax-efficient-investing" + S: ("Tax-Efficient Investing & Planning | Financial 1 Wealth", None),
    "/videos-blog" + S: ("Retirement & Tax Videos and Articles | Financial 1 Wealth", None),
    "/who-we-serve" + S: ("Who We Serve | Financial 1 Wealth", None),
}


# The theme styles banner titles as <h6>, which search engines read as the least important heading.
# Each page needs one <h1>, so the banner title becomes the <h1> and keeps its <h6> look. The two
# contact banners both say "Contact Us", so there the <h2> naming the office is used instead.
USE_H2 = {"/contact-florida-office" + S, "/contact-maryland-office" + S}
HEADING_CSS = """<style id="main-heading-css">
.row .col h1.main-heading{font-family:Montserrat;font-size:44px;line-height:54px;font-weight:600}
.row .col h1.vc_custom_heading.main-heading-2{font-size:36px!important;line-height:44px!important;font-weight:700}
@media only screen and (max-width:1300px) and (min-width:1000px){.row .col h1.vc_custom_heading.main-heading-2{font-size:31px!important;line-height:38px!important}}
@media only screen and (max-width:999px) and (min-width:691px){.row .col h1.main-heading{font-size:33px;line-height:41px}.row .col h1.vc_custom_heading.main-heading-2{font-size:29px!important;line-height:36px!important}}
@media only screen and (max-width:690px){.row .col h1.main-heading{font-size:29px;line-height:36px}.row .col h1.vc_custom_heading.main-heading-2{font-size:27px!important;line-height:33px!important}}
</style>"""


def main_heading(page, head, rest):
    """Give a page without an <h1> one, using a title it already shows."""
    if not re.search(r"<h1\b", rest):
        if page in USE_H2:
            rest, n = re.subn(r'<h2( style="[^"]*") class="([^"]*)" ?>(.*?)</h2>',
                              r'<h1\1 class="\2 main-heading-2">\3</h1>', rest, count=1, flags=re.S)
        else:
            rest, n = re.subn(r"<h6>(.*?)</h6>", r'<h1 class="main-heading">\1</h1>', rest, count=1, flags=re.S)
        if not n:
            raise SystemExit("%s: add a main heading (<h1>)" % page)
    if 'main-heading' in rest:
        head = re.sub(r'\s*<style id="main-heading-css">.*?</style>', "", head, flags=re.S)
        head = head.rstrip() + "\n" + HEADING_CSS + "\n"
    return head, rest


def put(page, head, pattern, tag, before):
    """Replace the tag matching pattern, or add it before another tag."""
    new, n = re.subn(pattern, lambda m: tag, head, count=1)
    if n:
        return new
    if before not in head:
        raise SystemExit("%s: cannot find %s" % (page, before))
    return head.replace(before, tag + "\n\t" + before, 1)


def main():
    entries, seen = [], set()
    for path in sorted(ROOT.rglob("index.html")):
        page = "/" + path.relative_to(ROOT).as_posix()[:-len("index.html")]
        text = path.read_bytes().decode("utf-8")
        head, rest = text.split("</head>", 1)
        if re.search(r"<meta name='robots' content='noindex", head):
            continue
        desc = DESCRIPTIONS.get(page)
        if desc:
            seen.add(page)
            d = html.escape(desc, quote=True)
            head = put(page, head, r'<meta name="description" content="[^"]*" ?/?>',
                       '<meta name="description" content="%s" />' % d, '<link rel="canonical"')
            head = put(page, head, r'<meta property="og:description" content="[^"]*" ?/?>',
                       '<meta property="og:description" content="%s" />' % d, '<meta property="og:url"')
        elif '<meta name="description"' not in head:
            raise SystemExit("%s: add a description" % page)
        head = put(page, head, r'<link rel="canonical" href="[^"]*" ?/?>',
                   '<link rel="canonical" href="%s%s" />' % (SITE, page), "<title>")
        head = put(page, head, r'<meta property="og:url" content="[^"]*" ?/?>',
                   '<meta property="og:url" content="%s%s" />' % (SITE, page), '<link rel="canonical"')
        if page in TITLES:
            title, heading = TITLES[page]
            old = re.search(r"<title>(.*?)</title>", head, re.S).group(1)
            head = head.replace(old, html.escape(title, quote=False))
            head = put(page, head, r'<meta property="og:title" content="[^"]*" ?/?>',
                       '<meta property="og:title" content="%s" />' % html.escape(title, quote=True), '<meta property="og:url"')
        if page in TITLES and heading:
            head = re.sub(r'("position":2,"name":)"[^"]*"', lambda m: m.group(1) + '"%s"' % heading, head, count=1)
        head = head.replace('<meta property="og:image" content="/', '<meta property="og:image" content="%s/' % SITE)
        head = structured_data.update(page, head, desc or "")
        head, rest = main_heading(page, head, rest)
        if page in TITLES and heading:
            rest = re.sub(r"(<h1\b[^>]*>).*?(</h1>)", lambda m: m.group(1) + html.escape(heading, quote=False) + m.group(2), rest, count=1, flags=re.S)
        path.write_bytes((head + "</head>" + rest).encode("utf-8"))
        entries.append("  <url><loc>%s%s</loc></url>" % (SITE, page))
    missing = set(DESCRIPTIONS) - seen
    if missing:
        raise SystemExit("No such page: %s" % ", ".join(sorted(missing)))
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries) + "\n</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nDisallow: /api/\n\nSitemap: %s/sitemap.xml\n" % SITE, encoding="utf-8")
    print("%d pages in the sitemap, %d descriptions" % (len(entries), len(seen)))


if __name__ == "__main__":
    main()
