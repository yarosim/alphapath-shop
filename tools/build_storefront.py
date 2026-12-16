#!/usr/bin/env python3
"""Write the AlphaPath citizenship storefront as static HTML."""
import html
import json
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://yarosim.github.io/alphapath-shop"
SITE = "AlphaPath"
CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "font-src 'self'; connect-src 'self'; form-action 'self'; frame-src 'none'; "
    "object-src 'none'; base-uri 'self'"
)

PAGES = []  # (loc path, include in sitemap)


def esc(value):
    return html.escape(str(value), quote=True)


def check_desc(text, where):
    if len(text) > 160:
        raise SystemExit(f"description too long ({len(text)}) in {where}: {text}")
    if text.endswith(" ") or text[-1].isalnum() is False and text[-1] not in ".!?":
        pass
    if not text.endswith("."):
        raise SystemExit(f"description should be a full sentence in {where}")


def head(title, desc, canonical, depth, og_alt, extra=""):
    check_desc(desc, title)
    pre = "../" * depth
    og = f"{BASE}/assets/og.png"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{esc(CSP)}">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{og}">
<meta property="og:image:alt" content="{esc(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#1e3a5f">
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{pre}assets/style.css">
{extra}
</head>
"""


def header(depth):
    pre = "../" * depth
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<p class="banner">Study aids for the naturalization interview. Not a law firm. Not affiliated with USCIS.</p>
<header class="site">
<div class="wrap bar">
<a class="logo" href="{pre}index.html"><img class="mark" src="{pre}assets/favicon.svg" alt="" width="36" height="36"><span>AlphaPath<small>Citizenship study tools</small></span></a>
<details class="menubox">
<summary>Menu</summary>
<nav class="primary" aria-label="Main">
<a href="{pre}index.html#shop">Shop</a>
<a href="{pre}index.html#checklist">Free checklist</a>
<a href="{pre}guides/which-civics-test.html">Which test</a>
<a href="{pre}faq.html">FAQ</a>
<a href="{pre}shipping.html">Delivery</a>
</nav>
</details>
</div>
</header>
"""


def footer(depth):
    pre = "../" * depth
    return f"""<footer>
<div class="wrap foot">
<div>
<a class="logo" href="{pre}index.html"><img class="mark" src="{pre}assets/favicon.svg" alt="" width="36" height="36"><span>AlphaPath</span></a>
<p>Printable study tools for the U.S. naturalization interview. Sold by PNS Global LLC. Payments go through Stripe, so the card statement currently shows YARO SECURITY.</p>
</div>
<div>
<h2>Shop</h2>
<a href="{pre}index.html#shop">All study tools</a>
<a href="{pre}p/mypathwayusa-2025-civics-test-study-kit.html">2025 civics study kit</a>
<a href="{pre}p/n400-interview-day-binder.html">Interview day binder</a>
<a href="{pre}p/reading-writing-drill.html">Reading and writing drill</a>
<a href="{pre}p/sixty-five-twenty-study-pack.html">65/20 study pack</a>
<a href="{pre}p/pathway-bundle.html">Pathway bundle</a>
</div>
<div>
<h2>Help</h2>
<a href="{pre}guides/which-civics-test.html">Which civics test</a>
<a href="{pre}shipping.html">Delivery and refunds</a>
<a href="{pre}faq.html">FAQ</a>
<a href="{pre}privacy.html">Privacy</a>
<a href="{pre}terms.html">Terms and refunds</a>
<a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a>
</div>
</div>
<div class="wrap"><p>© 2026 AlphaPath. Prices in USD. Files are for personal study and may not be resold.</p></div>
</footer>
<script src="{pre}assets/app.js" defer></script>
</body>
</html>
"""


def write_page(rel, title, desc, depth, body, extra="", robots=None, sitemap=True):
    canonical = f"{BASE}/{rel}" if rel != "index.html" else f"{BASE}/"
    if robots:
        extra = f'<meta name="robots" content="{esc(robots)}">\n' + extra
    doc = head(title, desc, canonical, depth, "AlphaPath wordmark on a navy study-guide cover.", extra)
    doc += header(depth)
    doc += body
    doc += footer(depth)
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(doc)
    if sitemap:
        PAGES.append(rel)
    print("page", rel)


def cover_svg(filename, kicker, title, price):
    safe_title = esc(title)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" role="img" aria-labelledby="t">
<title id="t">{safe_title}</title>
<rect width="800" height="600" fill="#1e3a5f"/>
<rect x="36" y="36" width="728" height="528" fill="#f4efe6"/>
<rect x="36" y="36" width="16" height="528" fill="#8a5a16"/>
<text x="72" y="120" fill="#8a5a16" font-family="Georgia, serif" font-size="22" font-weight="700">{esc(kicker.upper())}</text>
<text x="72" y="220" fill="#1a2332" font-family="Georgia, serif" font-size="48" font-weight="700">{safe_title}</text>
<text x="72" y="430" fill="#1e3a5f" font-family="Georgia, serif" font-size="28">{esc(price)}</text>
<text x="72" y="470" fill="#3f3a34" font-family="Georgia, serif" font-size="18">AlphaPath · printable study aid</text>
</svg>
"""
    path = os.path.join(ROOT, "assets", "covers", filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(svg)


def product_ld(name, desc, price, url, image, sku, availability):
    data = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": name,
        "description": desc,
        "image": image,
        "sku": sku,
        "brand": {"@type": "Brand", "name": "AlphaPath"},
        "offers": {
            "@type": "Offer",
            "priceCurrency": "USD",
            "price": f"{price:.2f}",
            "availability": availability,
            "url": url,
        },
    }
    return '<script type="application/ld+json">' + json.dumps(data) + "</script>"


def crumbs_ld(items):
    data = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }
    return '<script type="application/ld+json">' + json.dumps(data) + "</script>"


PRODUCTS = [
    {
        "rel": "p/mypathwayusa-2025-civics-test-study-kit.html",
        "slug": "civics-kit",
        "cover": "civics-kit.svg",
        "kicker": "2025 civics test",
        "name": "2025 Civics Study Kit",
        "price": 12.0,
        "stripe": "https://buy.stripe.com/eVqaEXc2w0OMdrYbzC2Jk0U",
        "hosted_confirmation": False,
        "sku": "mypathwayusa-2025-civics-test-study-kit",
        "desc": "An 8-week plan, five mock tests, fill-in worksheets, and an Excel tracker for the 128-question 2025 civics test.",
        "lead": "Study the 128 official questions on the 2025 civics test with a week-by-week plan, mock tests, and a tracker.",
        "includes": [
            "8-week study plan",
            "5 mock tests",
            "Fill-in worksheets",
            "Excel tracker",
        ],
        "file_note": "The download is the file already attached to this Stripe payment link. That file is delivered after payment by the existing download page. It is not stored in this repository.",
        "fit": "People who will take the 2025 civics test: USCIS gives that test to applicants who file Form N-400 on or after October 20, 2025.",
        "not": "If you filed Form N-400 before October 20, 2025, USCIS says you take the 2008 civics test. This kit is built for the 2025 list. Use the 2008 materials on the USCIS study page instead.",
    },
    {
        "rel": "p/n400-interview-day-binder.html",
        "slug": "binder",
        "cover": "binder.svg",
        "kicker": "Interview day",
        "name": "N-400 Interview Day Binder",
        "price": 9.0,
        "stripe": "https://buy.stripe.com/3cI28raYs696afMavy2Jk0S",
        "hosted_confirmation": False,
        "sku": "n400-interview-day-binder",
        "desc": "A 12-page printable binder for the documents, trips, addresses, and changes you may be asked about at the N-400 interview.",
        "lead": "Walk in with the papers, dates, and trips in one printed binder, organized from public USCIS document topics.",
        "includes": [
            "A read-this-first page that lists the USCIS sources the binder was checked against",
            "Core items checklist: interview notice, Green Card, photo ID, passports",
            "Documents that depend on your own answers, such as a name change or court records",
            "Trip log, address history, and employment or school history",
            "A page for what changed after you filed, questions for an attorney, and a night-before list",
        ],
        "file_note": "The download is the 12-page PDF already attached to this Stripe payment link. It is delivered after payment. It is not stored in this repository.",
        "fit": "Green card holders getting ready for the naturalization interview, and family members helping them organize papers.",
        "not": "The binder is an organizer. It does not say whether you are eligible or what you should answer. Follow your own interview notice.",
    },
    {
        "rel": "p/reading-writing-drill.html",
        "slug": "reading",
        "cover": "reading.svg",
        "kicker": "English test",
        "name": "Reading and Writing Drill",
        "price": 8.0,
        "stripe": "https://buy.stripe.com/4gM7sLfeIapm5Zwavy2Jk1g",
        "hosted_confirmation": True,
        "sku": "reading-writing-drill",
        "desc": "Printable reading and writing practice built only from the vocabulary lists USCIS publishes for the naturalization test.",
        "lead": "Read twelve sentences out loud and take twelve dictation lines. Every word is on the USCIS reading or writing list.",
        "includes": [
            "The published reading vocabulary, grouped the way the USCIS large-print list groups it",
            "Twelve original sentences to read aloud",
            "The published writing vocabulary",
            "Twelve dictation lines and a helper answer key",
        ],
        "file_note": "This payment link shows Stripe’s own confirmation page and does not send you back to this website. The PDF is released the same way as the $12 civics kit and the $9 interview binder: the shop confirms the payment with Stripe, then the download page gives you the file. Each link is short-lived. The page works for 30 days, so bookmark it. If that page does not open, email yarosimpro@gmail.com with your Stripe receipt.",
        "fit": "Applicants practicing the English reading test (1 of 3 sentences) and writing test (1 of 3 sentences).",
        "not": "These are not the sentences an officer will use. USCIS chooses the sentences. This drill only uses the published word lists (large-print versions marked rev. 07/14).",
    },
    {
        "rel": "p/sixty-five-twenty-study-pack.html",
        "slug": "6520",
        "cover": "sixty-five-twenty.svg",
        "kicker": "65/20 consideration",
        "name": "65/20 Civics Study Pack",
        "price": 7.0,
        "stripe": "https://buy.stripe.com/9B68wP2rWcxudrY0UY2Jk1h",
        "hosted_confirmation": True,
        "sku": "sixty-five-twenty-study-pack",
        "desc": "The 20 starred questions from the 2025 civics list, for applicants who qualify to study only that shorter set.",
        "lead": "Study the 20 asterisk questions. On test day the officer asks 10 of them, and 6 correct answers pass.",
        "includes": [
            "The 20 questions marked with an asterisk in USCIS form M-1778 (09/25)",
            "The acceptable answers printed in that document, except current officials",
            "Blank lines for the Speaker, President, Vice President, and your governor, with the USCIS instruction to check test updates",
        ],
        "file_note": "This payment link shows Stripe’s own confirmation page and does not send you back to this website. The PDF is released the same way as the $12 civics kit and the $9 interview binder: the shop confirms the payment with Stripe, then the download page gives you the file. Each link is short-lived. The page works for 30 days, so bookmark it. If that page does not open, email yarosimpro@gmail.com with your Stripe receipt.",
        "fit": "Applicants who are 65 or older and have been lawful permanent residents for at least 20 years, and the people studying with them. USCIS also allows that civics test to be taken in the language of the applicant's choice.",
        "not": "This pack is the 2025 starred list, not the 2008 list. Filing before October 20, 2025 means the 2008 test. This pack does not decide whether you qualify for the exception.",
    },
    {
        "rel": "p/pathway-bundle.html",
        "slug": "bundle",
        "cover": "bundle.svg",
        "kicker": "All four tools",
        "name": "Pathway Bundle",
        "price": 29.0,
        "stripe": "https://buy.stripe.com/dRmaEX5E81SQ5ZwfPS2Jk1i",
        "hosted_confirmation": True,
        "sku": "pathway-bundle",
        "desc": "The civics study kit, interview binder, reading and writing drill, and 65/20 pack together for $29.",
        "lead": "All four paid study tools. Bought separately they are $36.",
        "includes": [
            "2025 Civics Study Kit ($12)",
            "N-400 Interview Day Binder ($9)",
            "Reading and Writing Drill ($8)",
            "65/20 Civics Study Pack ($7)",
        ],
        "file_note": "This payment link shows Stripe’s own confirmation page and does not send you back to this website. The four files are released the same way as the $12 civics kit and the $9 interview binder: the shop confirms the payment with Stripe, then the download page gives you the files. Each link is short-lived. The page works for 30 days, so bookmark it. If that page does not open, email yarosimpro@gmail.com with your Stripe receipt.",
        "fit": "Someone who wants the full set and would rather pay once.",
        "not": "The civics kit and the 65/20 pack follow the 2025 list. If you filed Form N-400 before October 20, 2025, USCIS says you take the 2008 test.",
    },
]


def product_card(product, depth):
    pre = "../" * depth
    pill = '<span class="pill live">Checkout live</span>' if product["stripe"] else '<span class="pill todo">Needs a payment link</span>'
    price = "Free" if product["price"] == 0 else f'${product["price"]:.2f}'
    return f"""<article class="card">
<a href="{pre}{product['rel']}"><img src="{pre}assets/covers/{product['cover']}" alt="Cover of {esc(product['name'])}" width="800" height="600"></a>
<div class="body">
{pill}
<h3><a href="{pre}{product['rel']}">{esc(product['name'])}</a></h3>
<p class="muted">{esc(product['lead'])}</p>
<p class="price">{price}</p>
</div>
</article>
"""


def buy_box(product):
    if not product.get("stripe"):
        raise SystemExit(f"missing Stripe link for {product['sku']}")
    button = f'<a class="btn wide" href="{esc(product["stripe"])}">Buy now · ${product["price"]:.2f}</a>'
    if product.get("hosted_confirmation"):
        after = "Stripe shows its own confirmation page and does not send you back to this website. Your file is released the same way as the $12 civics kit and the $9 interview binder: the shop confirms the payment with Stripe, then the download page gives you the file."
    else:
        after = "After you pay, Stripe opens the download page. The shop confirms the payment with Stripe before the file is released."
    note = (
        "Secure checkout on Stripe. Sold by PNS Global LLC. The card statement currently shows YARO SECURITY. "
        + after
        + " Each download link is short-lived. The page works for 30 days, so bookmark it. Stripe also emails a receipt."
    )
    includes = "".join(f"<li>{esc(item)}</li>" for item in product["includes"])
    return f"""<div class="buybox">
<p class="kicker">{esc(product['kicker'])}</p>
<h1>{esc(product['name'])}</h1>
<p class="price">${product['price']:.2f}</p>
{button}
<p class="note">{note}</p>
<h2>What’s included</h2>
<ul>{includes}</ul>
</div>
"""


def write_products():
    for product in PRODUCTS:
        avail = "https://schema.org/InStock" if product["stripe"] else "https://schema.org/PreOrder"
        url = f"{BASE}/{product['rel']}"
        image = f"{BASE}/assets/covers/{product['cover']}"
        ld = product_ld(product["name"], product["desc"], product["price"], url, image, product["sku"], avail)
        ld += crumbs_ld([
            ("Home", f"{BASE}/"),
            ("Shop", f"{BASE}/#shop"),
            (product["name"], url),
        ])
        body = f"""<main id="main">
<div class="wrap">
<p class="crumbs"><a href="../index.html">Home</a> / <a href="../index.html#shop">Shop</a> / {esc(product['name'])}</p>
<div class="product">
<img src="../assets/covers/{product['cover']}" alt="Cover of {esc(product['name'])}" width="800" height="600">
{buy_box(product)}
</div>
<div class="narrow prose">
<h2>Who it’s for</h2>
<p>{esc(product['fit'])}</p>
<h2>Please read this</h2>
<div class="callout"><p>{esc(product['not'])}</p></div>
<h2>The file</h2>
<p>{esc(product['file_note'])}</p>
<p>Official rules change. Before an interview, check <a href="https://www.uscis.gov/citizenship/find-study-materials-and-resources/study-for-the-test">USCIS: Study for the Test</a> and <a href="https://www.uscis.gov/citizenship/testupdates">civics test updates</a>. AlphaPath is not USCIS and this is not legal advice.</p>
</div>
</div>
</main>
"""
        title = f"{product['name']} · AlphaPath"
        write_page(product["rel"], title, product["desc"], 1, body, extra=ld)


def write_home():
    cards = "\n".join(product_card(p, 0) for p in PRODUCTS)
    org = {
        "@context": "https://schema.org",
        "@type": "OnlineStore",
        "name": "AlphaPath",
        "url": BASE + "/",
        "description": "Printable study tools for the U.S. naturalization interview.",
        "email": "yarosimpro@gmail.com",
    }
    ld = '<script type="application/ld+json">' + json.dumps(org) + "</script>"
    desc = "Printable study tools for the U.S. naturalization interview, including the 2025 civics test, an N-400 binder, and English drills."
    body = f"""<main id="main">
<section class="hero">
<div class="wrap hero-grid">
<div>
<p class="kicker">U.S. naturalization interview</p>
<h1>A clearer path through the civics test.</h1>
<p class="lede">Printable study tools for people preparing for the naturalization interview: the 2025 civics list, the English reading and writing words USCIS publishes, and a binder for the papers you bring.</p>
<div class="actions">
<a class="btn" href="#shop">Shop the study tools</a>
<a class="btn secondary" href="#checklist">Get the free checklist</a>
</div>
<ul class="facts">
<li>Every paid product checks out on Stripe</li>
<li>Files open after the payment is confirmed</li>
<li>No accounts and no ads on these pages</li>
</ul>
</div>
<aside class="study-card">
<p class="kicker">Question 2 of the 2025 list</p>
<p class="q">What is the supreme law of the land?</p>
<details>
<summary>Show the USCIS answer</summary>
<p>The acceptable answer printed by USCIS is “(U.S.) Constitution.” This question is one of the 20 marked for the 65/20 study set in form M-1778 (09/25).</p>
</details>
<p class="note"><a href="guides/which-civics-test.html">Which test you take depends on your filing date.</a></p>
</aside>
</div>
</section>
<section class="section">
<div class="wrap">
<div class="section-head">
<h2>Three facts from USCIS</h2>
<p class="muted"><a href="guides/which-civics-test.html">Read the full rules</a></p>
</div>
<div class="steps">
<article class="step"><span>01</span><h3>Filing date picks the test</h3><p>File Form N-400 before October 20, 2025, and USCIS gives the 2008 civics test. File on or after that date, and USCIS gives the 2025 test.</p></article>
<article class="step"><span>02</span><h3>2025 scoring is 12 of up to 20</h3><p>The officer asks up to 20 questions from a list of 128. Twelve correct answers pass. Nine incorrect answers fail. The officer stops at either point.</p></article>
<article class="step"><span>03</span><h3>English is read, write, and speak</h3><p>Speaking is judged during the N-400 interview. You must read 1 of 3 sentences correctly and write 1 of 3 sentences correctly.</p></article>
</div>
</div>
</section>
<section class="section" id="shop">
<div class="wrap">
<div class="section-head">
<h2>Study tools</h2>
<p class="muted">Five study tools. All of them check out on Stripe.</p>
</div>
<div class="grid">
{cards}
</div>
</div>
</section>
<section class="wrap" id="checklist">
<div class="magnet">
<div>
<p class="kicker">Free</p>
<h2>Interview morning checklist</h2>
<p>A one-page PDF for the night before and the morning of the interview: what to pull from your notice, which civics list matches your filing date, and the official pages to re-check.</p>
<p>No email is required. The PDF downloads from this page.</p>
<a class="btn" href="products/interview-morning-checklist.pdf">Download the free checklist</a>
</div>
<div>
<p><strong>On the page</strong></p>
<ul>
<li>What to set out the night before</li>
<li>What to carry the morning of the interview</li>
<li>Which civics list matches your filing date</li>
<li>The USCIS pages to re-check</li>
</ul>
</div>
</div>
</section>
</main>
"""
    write_page("index.html", "AlphaPath · Study tools for the naturalization interview", desc, 0, body, extra=ld)


def write_guide():
    desc = "How USCIS chooses the 2008 or 2025 civics test, how each test is scored, and what the English and 65/20 rules say."
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "Which civics test will I take?",
        "author": {"@type": "Organization", "name": "AlphaPath"},
        "dateModified": "2026-12-16",
        "mainEntityOfPage": f"{BASE}/guides/which-civics-test.html",
    }
    extra = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
    body = """<main id="main">
<div class="wrap narrow prose">
<p class="crumbs"><a href="../index.html">Home</a> / Which civics test</p>
<h1>Which civics test will I take?</h1>
<p class="lede">USCIS uses the date you file Form N-400 to choose the civics test. The sentences below are the rules USCIS publishes, with links. This page is not legal advice and AlphaPath is not USCIS.</p>
<h2>Filing date</h2>
<p>On the page <a href="https://www.uscis.gov/citizenship/find-study-materials-and-resources/study-for-the-test">Study for the Test</a>, USCIS says applicants who file Form N-400 before October 20, 2025 take the 2008 naturalization civics test. Applicants who file on or after October 20, 2025 take the 2025 naturalization civics test.</p>
<h2>2008 test</h2>
<p>The officer asks up to 10 questions from a list of 100. You must answer 6 correctly to pass. You fail if you answer 5 of the 10 incorrectly. The officer stops when you have 6 correct or 5 incorrect.</p>
<h2>2025 test</h2>
<p>The officer asks 20 questions from a list of 128. You must answer 12 correctly to pass. You fail if you answer 9 incorrectly. The officer stops when you have 12 correct or 9 incorrect. The same rule is on the <a href="https://www.uscis.gov/citizenship-resource-center/naturalization-test-and-study-resources/2025-civics-test">2025 Civics Test</a> page. USCIS says this test follows Executive Order 14161.</p>
<p>Some answers name a person who is in office now. USCIS tells applicants to use the name of the official serving at the interview and to check <a href="https://www.uscis.gov/citizenship/testupdates">civics test updates</a>.</p>
<h2>65/20 special consideration</h2>
<p>If you are 65 or older and have lived in the United States as a lawful permanent resident for 20 or more years, USCIS says you study 20 questions marked with an asterisk. The officer asks 10 of those 20. You need 6 correct. You may take the civics test in the language of your choice. The 2008 and 2025 lists each have their own set of 20. This shop’s 65/20 pack is the 2025 set only.</p>
<h2>English</h2>
<p>USCIS says you must show you can read, write, and speak basic English. Speaking is judged by the officer during the N-400 interview. For reading, you must read 1 of 3 sentences correctly. For writing, you must write 1 of 3 sentences correctly. Vocabulary lists are published as PDFs: the <a href="https://www.uscis.gov/sites/default/files/document/guides/reading_vocab_largeprint.pdf">reading list</a> and the <a href="https://www.uscis.gov/sites/default/files/document/guides/writing_vocab_largeprint.pdf">writing list</a>.</p>
<h2>How many people are in this process</h2>
<p>This is not a count of people who buy study guides. It is the official size of the naturalization process. The Office of Homeland Security Statistics, in the 2024 Yearbook of Immigration Statistics, Table 21, reports 994,130 applications for naturalization filed in fiscal year 2024 and 818,570 persons naturalized. USCIS, in its Fiscal Year 2024 statistical report, rounds those figures to about 994,100 Form N-400 receipts and 818,500 new citizens. Fiscal year 2024 ran from October 1, 2023 through September 30, 2024.</p>
<h2>What this shop sells for that test</h2>
<ul>
<li><a href="../p/mypathwayusa-2025-civics-test-study-kit.html">2025 Civics Study Kit</a> for the 128-question list</li>
<li><a href="../p/sixty-five-twenty-study-pack.html">65/20 Civics Study Pack</a> for the starred 2025 questions</li>
<li><a href="../p/reading-writing-drill.html">Reading and Writing Drill</a> using the published word lists</li>
<li><a href="../p/n400-interview-day-binder.html">N-400 Interview Day Binder</a> for organizing papers</li>
</ul>
</div>
</main>
"""
    write_page("guides/which-civics-test.html", "Which civics test will I take? · AlphaPath", desc, 1, body, extra=extra)


def write_simple():
    faq = [
        ("How do I pay?", "Every paid product uses a Stripe payment link. Checkout happens on Stripe. The shop never sees your card number."),
        ("What name appears on my card?", "These products are sold by PNS Global LLC. Payments run through the shop’s Stripe account, so checkout and the card statement currently show YARO SECURITY. Email yarosimpro@gmail.com if a charge is unclear."),
        ("How do I get the file?", "The shop confirms the payment with Stripe, then the download page gives you the file. Each link is short-lived. The page works for 30 days, so bookmark it. Stripe also emails a receipt. The $12 kit and the $9 binder open that download page from Stripe. The $8 drill, the $7 pack, and the $29 bundle stay on Stripe’s own confirmation page and do not send you back to this website. The file is still released the same way. If the download page does not open, email yarosimpro@gmail.com with the receipt."),
        ("Is the free checklist emailed?", "No. There is no email form. The checklist is a PDF on the homepage. Use Download the free checklist."),
        ("Are you USCIS or a law firm?", "No. AlphaPath is not affiliated with USCIS, and these files are not legal advice. Rules and answers that name current officials can change. Use the USCIS pages linked on each product."),
        ("Which civics test should I buy for?", "USCIS assigns the 2008 test if you file Form N-400 before October 20, 2025, and the 2025 test if you file on or after that date. The civics kit and the 65/20 pack in this shop follow the 2025 list."),
        ("What if a file will not open?", "Email yarosimpro@gmail.com with your Stripe receipt. If a file is damaged or will not open, the shop will fix it or refund you. Refunded orders lose access to the download page."),
        ("Can I resell the files?", "No. Files are for your own study. Do not resell or redistribute them."),
    ]
    entities = [{
        "@type": "Question",
        "name": q,
        "acceptedAnswer": {"@type": "Answer", "text": a.replace('\\"', '"')},
    } for q, a in faq]
    # The FAQ answers above don't include escaped quotes except one. Build cleanly.
    entities = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in [
        (q, a.replace('\\"', '"')) for q, a in faq
    ]]
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities}) + "</script>"
    blocks = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
    write_page(
        "faq.html",
        "FAQ · AlphaPath",
        "Answers about Stripe checkout, how downloads are delivered, the free checklist, and which civics test this shop covers.",
        0,
        f'<main id="main"><div class="wrap narrow prose"><h1>Frequently asked questions</h1>{blocks}</div></main>',
        extra=ld,
    )

    write_page(
        "shipping.html",
        "Delivery and refunds · AlphaPath",
        "How paid files are delivered after Stripe checkout, and what to do if a file will not open.",
        0,
        """<main id="main"><div class="wrap narrow prose"><h1>Delivery and refunds</h1>
<h2>Every paid product</h2>
<p>Nothing is shipped and there is no shipping fee. You pay on Stripe. The shop confirms the payment with Stripe before the file is released. Each download link is short-lived. The page works for 30 days, so bookmark it. Stripe also emails a receipt.</p>
<p>The $12 civics kit and the $9 interview binder open that download page from Stripe. The $8 reading drill, the $7 65/20 pack, and the $29 bundle use Stripe’s own confirmation page. They do not send you back to this website. The file is still released the same way as the kit and the binder.</p>
<h2>If a file will not open</h2>
<p>Email <a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a> with your Stripe receipt. If a file is damaged or will not open, the shop will fix it or refund you. A refunded order loses access to the download page.</p>
<h2>Printed orders from before December 16, 2026</h2>
<p>If you bought a printed item from this shop before the catalog became digital-only, email a photo of a damaged or wrong item within 30 days of delivery. The shop will reprint it or refund it.</p>
<p>See also the <a href="terms.html">terms and refunds</a>.</p>
</div></main>""",
    )

    write_page(
        "privacy.html",
        "Privacy · AlphaPath",
        "What this shop collects. The pages have no analytics and no email signup form.",
        0,
        """<main id="main"><div class="wrap narrow prose"><h1>Privacy</h1>
<p class="muted">Last updated December 16, 2026.</p>
<p>Security-related products from the previous catalog were sold by Yaro Security. The citizenship study tools on this site are sold by PNS Global LLC. Payments still run through the same Stripe account, so a card statement shows YARO SECURITY.</p>
<h2>What these pages collect</h2>
<p>The shop pages do not run analytics and do not set advertising cookies. The free checklist is a PDF link. There is no email signup form on these pages.</p>
<h2>Payments</h2>
<p>Checkout for every paid product happens on Stripe. Stripe collects what it needs to take payment, such as your email and payment details. This shop does not see or store your card number. Stripe’s privacy policy covers that checkout.</p>
<h2>Downloads</h2>
<p>Paid files are released after the shop confirms the payment with Stripe. Download pages work for 30 days. The reading drill, the 65/20 pack, and the bundle leave you on Stripe’s confirmation page instead of sending you back to this website. The file is still released the same way as the civics kit and the interview binder.</p>
<h2>Hosting</h2>
<p>The pages are hosted on GitHub Pages. GitHub and Cloudflare process technical data such as IP addresses to deliver the site, under their own policies.</p>
<h2>Contact</h2>
<p>Email <a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a> to ask about an order.</p>
</div></main>""",
    )

    write_page(
        "terms.html",
        "Terms and refunds · AlphaPath",
        "Terms of sale for AlphaPath study tools, including digital delivery, refunds, and the limit that these files are not legal advice.",
        0,
        """<main id="main"><div class="wrap narrow prose"><h1>Terms and refunds</h1>
<p class="muted">Last updated December 16, 2026.</p>
<p>These terms apply when you buy from AlphaPath. The citizenship study tools are sold by PNS Global LLC. Checkout uses Stripe, so the receipt and the card statement currently show YARO SECURITY. Placing an order means you agree to these terms.</p>
<h2>Products and prices</h2>
<p>Prices are in U.S. dollars and are the prices on the live Stripe payment links: civics kit $12, interview binder $9, reading and writing drill $8, 65/20 pack $7, and the bundle $29. The free checklist is $0.</p>
<h2>Not legal advice</h2>
<p>The files are study organizers and practice sheets. They are not legal advice, not a government form, and not a statement that you qualify for naturalization or for the 65/20 exception. USCIS rules control. AlphaPath is not affiliated with USCIS.</p>
<h2>Digital downloads</h2>
<p>No shipping. The shop confirms the payment with Stripe, then the download page gives you the file. Links are short-lived. The page works for 30 days. The reading drill, the 65/20 pack, and the bundle show Stripe’s confirmation page and do not send you back to this website. The file is still released the same way as the civics kit and the interview binder. Files are for your own study. Do not resell them. If a file is damaged or will not open, email the shop and it will fix the file or refund you. A refunded order loses access.</p>
<h2>Earlier printed orders</h2>
<p>If you bought a printed item before December 16, 2026, email a photo of a damaged, defective, or wrong item to yarosimpro@gmail.com within 30 days of delivery. The shop will reprint it or refund it.</p>
<h2>Contact</h2>
<p><a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a></p>
</div></main>""",
    )

    write_page(
        "thanks.html",
        "Order received · AlphaPath",
        "Your Stripe payment was received. The download page is the one Stripe opened after checkout.",
        0,
        """<main id="main"><div class="wrap narrow prose"><h1>Your payment was received</h1>
<p>Stripe emails a receipt. Paid files are released after the shop confirms the payment with Stripe. The download page works for 30 days, so bookmark it. The reading drill, the 65/20 pack, and the bundle stay on Stripe’s confirmation page and do not send you here. Their files are still released the same way as the $12 kit and the $9 binder.</p>
<p>If you do not have the file, email <a href="mailto:yarosimpro@gmail.com">yarosimpro@gmail.com</a> with the Stripe receipt.</p>
<p><a class="btn" href="index.html#shop">Back to the shop</a></p>
</div></main>""",
        robots="noindex",
        sitemap=False,
    )


def write_404():
    # GitHub Pages serves 404.html at the missing URL, so links must be root-absolute.
    desc = "That page is not on AlphaPath. The shop now sells naturalization study tools."
    check_desc(desc, "404")
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{esc(CSP)}">
<title>Page not found · AlphaPath</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex">
<link rel="canonical" href="{BASE}/404.html">
<meta name="theme-color" content="#1e3a5f">
<link rel="icon" href="/alphapath-shop/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/alphapath-shop/assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<p class="banner">Study aids for the naturalization interview. Not a law firm. Not affiliated with USCIS.</p>
<header class="site"><div class="wrap bar">
<a class="logo" href="/alphapath-shop/index.html"><img class="mark" src="/alphapath-shop/assets/favicon.svg" alt="" width="36" height="36"><span>AlphaPath<small>Citizenship study tools</small></span></a>
</div></header>
<main id="main"><div class="wrap narrow prose"><h1>Page not found</h1>
<p>That address is not in the shop. Older product pages were removed when AlphaPath became a naturalization study shop.</p>
<p><a class="btn" href="/alphapath-shop/index.html">Back to the shop</a></p>
</div></main>
</body>
</html>
"""
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as handle:
        handle.write(doc)


def write_seo_files():
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for rel in PAGES:
        loc = f"{BASE}/" if rel == "index.html" else f"{BASE}/{rel}"
        lines.append(f"<url><loc>{esc(loc)}</loc><lastmod>2026-12-16</lastmod></url>")
    lines.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    robots = """User-agent: *
Allow: /
Disallow: /products/reading-writing-drill.pdf
Disallow: /products/sixty-five-twenty-study-pack.pdf
Disallow: /products/pathway-bundle-contents.pdf

Sitemap: https://yarosim.github.io/alphapath-shop/sitemap.xml
"""
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as handle:
        handle.write(robots)


def write_og_and_pins():
    og_path = os.path.join(ROOT, "assets", "og.png")
    image = Image.new("RGB", (1200, 630), "#1e3a5f")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 18, 630), fill="#8a5a16")
    font_lg = ImageFont.load_default(size=72)
    font_sm = ImageFont.load_default(size=32)
    draw.text((72, 180), "AlphaPath", fill="#f4efe6", font=font_lg)
    draw.text((72, 290), "Study tools for the", fill="#f4efe6", font=font_sm)
    draw.text((72, 340), "naturalization interview", fill="#f4efe6", font=font_sm)
    image.save(og_path, "PNG")

    pin_dir = os.path.join(ROOT, "marketing", "draft-pins")
    os.makedirs(pin_dir, exist_ok=True)
    pins = [
        ("pin-checklist.png", "Free PDF", "Interview morning\nchecklist", "Night before and morning of"),
        ("pin-score.png", "2025 civics test", "12 correct\nout of up to 20", "Officer stops at 12 correct or 9 wrong"),
        ("pin-filing-date.png", "Which test?", "Filing date\nOctober 20, 2025", "Before: 2008 test. On or after: 2025 test."),
    ]
    title_font = ImageFont.load_default(size=64)
    small_font = ImageFont.load_default(size=28)
    kicker_font = ImageFont.load_default(size=26)
    for name, kicker, title, foot in pins:
        pin = Image.new("RGB", (1000, 1500), "#f4efe6")
        d = ImageDraw.Draw(pin)
        d.rectangle((0, 0, 1000, 28), fill="#8a5a16")
        d.rectangle((0, 1400, 1000, 1500), fill="#1e3a5f")
        d.text((80, 180), kicker.upper(), fill="#8a5a16", font=kicker_font)
        y = 280
        for line in title.split("\n"):
            d.text((80, y), line, fill="#1a2332", font=title_font)
            y += 84
        d.text((80, 1180), foot, fill="#1e3a5f", font=small_font)
        d.text((80, 1430), "AlphaPath  ·  draft, not posted", fill="#f4efe6", font=small_font)
        pin.save(os.path.join(pin_dir, name), "PNG")


def write_products_readme():
    text = """# Product files

These PDFs were built for the citizenship storefront.

| File | Role |
| --- | --- |
| `interview-morning-checklist.pdf` | Free lead magnet. Linked from the home page. |
| `reading-writing-drill.pdf` | Source PDF for the $8 drill. Buyers get the file from the Stripe download page, not from this folder. |
| `sixty-five-twenty-study-pack.pdf` | Source PDF for the $7 pack. Buyers get the file from the Stripe download page, not from this folder. |
| `pathway-bundle-contents.pdf` | Packing list only. The $29 bundle link must deliver the four study files, not this sheet. |

The $12 civics kit and the $9 interview binder are delivered by the Stripe links already on their product pages. Those binaries are not in this folder.

GitHub Pages publishes every file in the branch it serves. The two paid PDFs and the packing list are still at public paths. `robots.txt` asks crawlers not to index those three paths. It does not block a direct download. Buyers are sent to Stripe, and the file they should receive is the one the download page releases after payment.

Rebuild with `python3 tools/build_pdfs.py` (needs `reportlab`).
"""
    with open(os.path.join(ROOT, "products", "README.md"), "w", encoding="utf-8") as handle:
        handle.write(text)


def main():
    covers = [
        ("civics-kit.svg", "2025 civics test", "Civics Study Kit", "$12"),
        ("binder.svg", "Interview day", "N-400 Binder", "$9"),
        ("reading.svg", "English test", "Reading & Writing", "$8"),
        ("sixty-five-twenty.svg", "65/20", "Starred Questions", "$7"),
        ("bundle.svg", "Four tools", "Pathway Bundle", "$29"),
    ]
    for filename, kicker, title, price in covers:
        # SVG <text> does not wrap. Keep titles short.
        cover_svg(filename, kicker, title, price)
    write_home()
    write_products()
    write_guide()
    write_simple()
    write_404()
    write_seo_files()
    write_og_and_pins()
    write_products_readme()


if __name__ == "__main__":
    main()
