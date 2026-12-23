#!/usr/bin/env python3
"""Write the questions and answers section on six pages, and make it findable in the site search.

Edit SECTIONS and run `python3 tools/build_questions.py`. Safe to run again: it replaces what it wrote before.
The answers include tax, Medicare and federal benefit rules: check them against the official source once a year.
Python 3 only, no packages.
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = "-financial-1-wealth-retire-with-confidence/"

# Page -> (section title, [(question, answer)]). The comment after an answer says what it is based on.
SECTIONS = {
    "/about-us" + S: ("Questions About Financial 1 Wealth", [
        ("What does Financial 1 Wealth do?",
         "Financial 1 Wealth is a financial planning and investment management firm founded by Tatyana Bunich in 2001. The team brings together financial advisors, CPAs and an in-house attorney, so investments, taxes, retirement income and estate planning are coordinated in one plan."),  # Website: About Us, Tatyana Bunich
        ("Where are your offices?",
         "Our main office is at 8850 Columbia 100 Parkway, Suite 403, in Columbia, Maryland. Our South Florida office is at 19495 Biscayne Blvd., Suite 410, in Aventura. We also have meeting locations in Boca Raton. Office hours are Monday to Friday, 10:00 AM to 5:00 PM."),  # Website: contact pages
        ("Do I have to live in Maryland or Florida to work with you?",
         "No. We work with clients in many parts of the United States by Zoom and phone as well as in our offices. Our representatives can only do business with residents of states where they are properly registered or licensed, so please ask us about your state."),  # Website: About Us, footer disclosure
        ("Who do you work with?",
         "We work with pre-retirees and retirees, federal employees, business owners, executives, athletes and entertainers, and foundations and endowments. Each plan is customized to the client’s needs and goals."),  # Website: Who We Serve, Financial Services
        ("How do I get started, and what does the first meeting cost?",
         "The first meeting, called a Wealth Preservation Session, is complimentary. You can meet by Zoom, by phone or in the office. Book online, or call 410-908-9293 in Maryland or 954-892-6020 in Florida."),  # Website: every page
    ]),
    "/tax-efficient-investing" + S: ("Tax Efficient Investing: Common Questions", [
        ("What is tax-efficient investing?",
         "Tax-efficient investing means considering taxes when you choose what to invest in, which type of account to hold it in, and when to sell. The aim is to manage how much of your return goes to taxes, both this year and in the future."),  # General definition
        ("What is tax-loss harvesting?",
         "Tax-loss harvesting means selling an investment for less than you paid and using that loss to offset capital gains. If your losses are larger than your gains, up to $3,000 a year ($1,500 if married filing separately) can generally reduce other income, and the rest carries forward to later years."),  # IRS Topic 409
        ("What is the wash sale rule?",
         "The wash sale rule generally stops you from deducting a loss right away if you buy the same or a substantially identical investment within 30 days before or after the sale. Purchases in your IRA can count too, so it helps to look at all of your accounts together."),  # IRS Publication 550
        ("Can you work with my own CPA?",
         "Yes. We have CPAs and accountants on staff, or we can work with yours."),  # Website: Tax Efficient Investing
    ]),
    "/investment-management" + S: ("Investment Management: Common Questions", [
        ("What does an investment manager do?",
         "An investment manager helps you choose a mix of investments that fits your goals, timeline and comfort with risk, then monitors it and adjusts it over time. All investing involves risk, including the possible loss of principal."),  # General definition
        ("What types of accounts can you help with?",
         "We help with traditional, Roth, SEP and SIMPLE IRAs, brokerage accounts and 529 education plans, along with planning and rollovers for workplace plans such as 401(k)s, 403(b)s and the Thrift Savings Plan (TSP)."),  # Website: Investment Management
        ("What should I consider before rolling over a 401(k)?",
         "Compare your choices first. You may be able to leave the money in your old plan, move it to a new employer’s plan, roll it into an IRA or take it in cash. Fees, investment choices, services, taxes and withdrawal rules can all differ."),  # General education, common rollover factors
    ]),
    "/retirement-planning" + S: ("Retirement Planning: Common Questions", [
        ("When should I start planning for retirement?",
         "The earlier you start, the more choices you usually have, but it is worth planning at any age. We work with people in their 40s through their 80s and beyond, including those who have already retired."),  # Website: Retirement Planning
        ("At what age do required minimum distributions start?",
         "Required minimum distributions, or RMDs, generally start for the year you turn 73. The first one is due by April 1 of the following year, and later ones by December 31 each year. Roth IRA owners do not have to take them during their lifetime."),  # IRS: RMD FAQs
        ("What is a Roth conversion?",
         "A Roth conversion moves money from a traditional retirement account to a Roth account. You generally pay income tax on the converted amount that year, and qualified withdrawals later are tax-free. A conversion cannot be undone, so it is important to look at the tax cost first."),  # IRS: Topic 309, Roth IRAs
        ("When can I start taking Social Security?",
         "You can start retirement benefits as early as age 62, but starting early permanently reduces the monthly amount. Full retirement age is 67 for people born in 1960 or later. Waiting past full retirement age increases the benefit until age 70."),  # Social Security Administration
        ("Does Medicare pay for long-term care?",
         "Generally, no. Medicare does not pay for most long-term care, such as ongoing help with bathing or dressing at home or in a nursing home. We can help you compare ways to plan for that cost."),  # Medicare.gov; website: Retirement Planning
    ]),
    "/estate-planning" + S: ("Estate Planning: Common Questions", [
        ("Do I need an estate plan?",
         "If you have a family or assets, you need an estate plan. It records your wishes and names the people who can act for you, which can make things easier for your family."),  # Website: Estate Planning
        ("What is the difference between a will and a trust?",
         "A will says who should receive your property after you die, and it usually goes through a court process called probate. A trust holds property for the people you name. A revocable living trust can also be used during your lifetime and can help avoid probate for what it holds."),  # Consumer Financial Protection Bureau; general definition
        ("What is a power of attorney?",
         "A power of attorney is a legal document that lets someone you choose act on your behalf, for example with your finances. Without one, your family might have to ask a court to appoint a guardian if you could no longer make decisions yourself."),  # Consumer Financial Protection Bureau
        ("Can I keep my own estate attorney?",
         "Yes. We have legal guidance in-house, or we can work with your estate attorney."),  # Website: Estate Planning
    ]),
    "/federal-employees-benefits" + S: ("Federal Employees Benefits: Common Questions", [
        ("What can I do with my TSP when I leave federal service?",
         "If your balance is $200 or more, you can leave it in the Thrift Savings Plan. You can also take a partial or full withdrawal, set up installment payments, buy an annuity, or roll money into an IRA or an eligible employer plan. Taxes, costs and investment choices differ, so compare them first."),  # TSP.gov
        ("Can I keep my federal health insurance when I retire?",
         "Usually, yes, if you retire with an immediate annuity and have been covered by the Federal Employees Health Benefits program for the 5 years of service right before you retire, or since your first chance to enroll. Your agency can confirm your eligibility."),  # 5 U.S.C. 8905(b)
        ("Does FEGLI life insurance cost more as I get older?",
         "It depends on the coverage. The Basic premium rate does not go up because of your age. Option B, which is additional coverage, is priced in five-year age bands starting at age 35, so its cost rises as you get older."),  # OPM.gov
    ]),
}

NOTE = ("This information is general and is not tax, legal or investment advice. Rules can change. "
        "Please talk with a qualified professional about your own situation.")

CSS = """<style id="questions-css">
.questions{padding:4vw 0}
.questions h2{color:#002958;margin-bottom:28px}
.questions-list{display:grid;grid-template-columns:1fr 1fr;gap:32px 56px}
.questions .container h3{color:#002958;font-size:21px;line-height:29px;font-weight:600;margin-bottom:8px}
.questions p{padding-bottom:0}
.questions .questions-note{margin-top:32px;font-size:14px;line-height:22px}
@media only screen and (max-width:999px){.questions{padding:48px 0}.questions .container{width:100%;max-width:none;padding:0}.questions-list{grid-template-columns:1fr;gap:28px}}
</style>"""

START, END = "<!-- questions start -->", "<!-- questions end -->"


def section(title, items):
    e = lambda s: html.escape(s, quote=False)
    qs = "\n".join('<div class="question"><h3>%s</h3><p>%s</p></div>' % (e(q), e(a)) for q, a in items)
    return ('%s\n<section class="questions full-width-section" aria-labelledby="questions-title"><div class="container">\n'
            '<h2 id="questions-title">%s</h2>\n<div class="questions-list">\n%s\n</div>\n'
            '<p class="questions-note">%s</p>\n</div></section>\n%s' % (START, e(title), qs, e(NOTE), END))


def main():
    index = ROOT / "search-index.js"
    text = index.read_text(encoding="utf-8")
    prefix, suffix = "window.F1_SEARCH_INDEX=", ";\n"
    entries = json.loads(text[len(prefix):-len(suffix)])
    for page, (title, items) in SECTIONS.items():
        path = ROOT / page.strip("/") / "index.html"
        s = path.read_bytes().decode("utf-8")
        s = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n", "", s, flags=re.S)
        s = re.sub(r'<style id="questions-css">.*?</style>\n', "", s, flags=re.S)
        # Goes right after the page's own content, before its last shared section.
        rows = [m.start() for m in re.finditer(r'<div id="fws_[^>]*has-global-section"', s)]
        if not rows:
            raise SystemExit("%s: cannot find where the section goes" % page)
        s = s[:rows[-1]] + section(title, items) + "\n" + s[rows[-1]:]
        s = s.replace("</head>", CSS + "\n</head>", 1)
        path.write_bytes(s.encode("utf-8"))
        entry = next(x for x in entries if x["url"] == page)
        entry["content"] = (entry["content"].split(" " + title + " ")[0] + " " + title + " "
                            + " ".join(q + " " + a for q, a in items))
    index.write_text(prefix + json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + suffix, encoding="utf-8")
    print("%d pages, %d questions" % (len(SECTIONS), sum(len(i) for _, i in SECTIONS.values())))


if __name__ == "__main__":
    main()
