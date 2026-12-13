#!/usr/bin/env python3
"""Builds Lotsheet's site from src/ into the folder root. Local only: the owner decides whether to publish it (GitHub
Pages from main, root, at https://coderalert0.github.io/lotsheet-site/). Standard library only, plus macOS `sips`
for the icon sizes and the social card.

    python3 -I src/build.py && python3 -I src/check.py

Written: index (features, pricing, FAQ), pricing, faq, support, privacy, terms, the state guide and one page per state
(from src/data/states.json, a copy of the app's sourced table), guides (profit calculator, reconditioning costs, bill of
sale and Buyers Guide, VIN check digit), a comparison page, 404, sitemap.xml, robots.txt (search and AI crawlers
allowed), llms.txt, llms-full.txt, the IndexNow key file, icons and img/og.png.
Set APP_ID once the App Store record exists; until then every page says "Coming soon to the App Store".
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content import (CHECKED, COMPETITORS, FAQS, FTC_DEALERS_GUIDE, FTC_RULE, ODOMETER_RULE, VIN_RULE, VPIC)  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE = "https://coderalert0.github.io/lotsheet-site/"
APP_ID = ""   # App Store Connect Apple ID (digits), once the record exists
APP = f"https://apps.apple.com/us/app/id{APP_ID}" if APP_ID else ""
NAME = "Lotsheet"
STORE_NAME = "Car Flipper: Lotsheet"
EMAIL = "laddothis@gmail.com"
UPDATED_ISO = "2026-12-12"
INDEXNOW_KEY = (SRC / "indexnow-key.txt").read_text().strip()
TAGLINE = "The back office for car flippers and small used-car lots"
SUMMARY = ("Lotsheet is an iPhone and iPad app for car flippers and small used-car dealers: scan a VIN (even with no "
           "signal), log the purchase, fees and every reconditioning cost with receipts, track the title, and see the "
           "profit on each car. It makes a bill of sale and the FTC Buyers Guide and counts your sales against your "
           "state's private-sale limit. No account; free for 3 cars in stock.")
e = html.escape
WINDOW = {"rolling12": "any 12 months", "calendar": "a calendar year", "fiscalJuly": "a fiscal year (July to June)"}

pages = {}      # path -> html
llms_full = []  # (title, url, text)


def jsonld(data):
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}


def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


ORG = {"@context": "https://schema.org", "@type": "Organization", "name": NAME, "url": BASE,
       "logo": BASE + "img/icon-512.png", "email": EMAIL}

APP_SCHEMA = {
    "@context": "https://schema.org", "@type": "MobileApplication", "name": STORE_NAME, "alternateName": NAME,
    "operatingSystem": "iOS 17 or later (iPhone, iPad)", "applicationCategory": "BusinessApplication",
    "description": SUMMARY, "url": BASE, "image": BASE + "img/icon-512.png",
    "offers": [
        {"@type": "Offer", "name": "Free", "price": "0", "priceCurrency": "USD",
         "description": "Up to 3 cars in stock; documents, CSV export and backups"},
        {"@type": "Offer", "name": "Lotsheet Pro Monthly", "price": "12.99", "priceCurrency": "USD",
         "description": "Auto-renewing monthly subscription with a 1-week free trial"},
        {"@type": "Offer", "name": "Lotsheet Pro Yearly", "price": "99.99", "priceCurrency": "USD",
         "description": "Auto-renewing yearly subscription with a 1-week free trial"},
    ],
}
if APP:
    APP_SCHEMA["downloadUrl"] = APP


def strip_tags(s):
    s = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", "", s)
    s = re.sub(r"<(h[1-3])[^>]*>", "\n\n## ", s)
    s = re.sub(r"<li[^>]*>", "\n- ", s)
    s = re.sub(r"<(p|tr|br)[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n\n", s)).strip()


def page(path, title, description, body, *, schema=(), crumb=None, kind="article", robots="index,follow"):
    url = BASE + ("" if path == "index.html" else path)
    depth = path.count("/")
    up = "../" * depth
    cta = (f'<a class="button" href="{APP}">Download on the App Store</a>' if APP
           else '<span class="soon">Coming soon to the App Store</span>')
    blocks = [ORG] if path == "index.html" else []
    blocks += list(schema)
    if crumb:
        blocks.append(crumbs([("Home", "")] + crumb))
    nav_crumb = ""
    if crumb:
        nav_crumb = '<nav class="crumbs" aria-label="Breadcrumb"><a href="' + up + 'index.html">Home</a>' + "".join(
            f' › <a href="{up}{u}">{e(n)}</a>' if i < len(crumb) - 1 else f' › <span>{e(n)}</span>'
            for i, (n, u) in enumerate(crumb)) + "</nav>"
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Lotsheet app icon: a ledger sheet and a car">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{BASE}img/og.png">
<link rel="icon" href="{up}favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="{up}icon.png">
<link rel="stylesheet" href="{up}style.css">
{''.join(jsonld(b) for b in blocks)}
</head>
<body>
<header><a class="brand" href="{up}index.html"><img src="{up}icon.png" alt="Lotsheet icon" width="36" height="36">{NAME}</a>
<nav><a href="{up}pricing.html">Pricing</a><a href="{up}state-private-sale-limits.html">State limits</a><a href="{up}guides.html">Guides</a><a href="{up}support.html">Support</a></nav></header>
<main>{nav_crumb}{body}</main>
<footer>
<p>{cta}</p>
<p><a href="{up}privacy.html">Privacy Policy</a> · <a href="{up}terms.html">Terms of Service</a> · <a href="{up}support.html">Support</a> · <a href="mailto:{EMAIL}?subject=Lotsheet">{EMAIL}</a></p>
<p class="fine">Lotsheet is a record-keeping tool, not legal or tax advice. Not affiliated with the FTC, NHTSA, any state DMV or any company named on this site. Facts checked {CHECKED}.</p>
</footer>
</body>
</html>
"""
    pages[path] = doc
    if robots.startswith("index"):
        llms_full.append((title, url, strip_tags(body)))


# ---------------------------------------------------------------- home, pricing, faq

FEATURES = [
    ("No account, no lost records", "Every change saves on your device instantly. A daily snapshot keeps the last 14 days, and a backup file goes wherever you like. Deleted cars wait 30 days in Recently Deleted."),
    ("VIN in seconds, even at the auction", "Scan the door-jamb barcode or the windshield plate. Lotsheet checks the VIN's check digit, decodes the model year and maker offline, and asks NHTSA for the model, trim and engine when you're online."),
    ("Every dollar on the car", "Purchase price; auction, title, transport and registration fees; reconditioning by category and vendor with receipt photos read on the device; holding cost per day; break-even and profit."),
    ("Your state's limit, counted", "Pick your state and Lotsheet counts your retail sales against its private-sale rule (rolling 12 months, calendar year or fiscal year), warns one sale before the limit, and cites the statute."),
    ("Paperwork on the phone", "A bill of sale both of you sign with a finger, and the FTC Used Car Rule's Buyers Guide in the Rule's exact wording. Print, email or save to Files."),
    ("Photos that stay put", "System camera with a grid and keep-shooting, library multi-select, drag to reorder, make the cover, share or save. Photos are stored at once, with no upload wait."),
    ("Title tracking", "Waiting for title, in hand, sent to buyer, lien; brand (clean, salvage, rebuilt, flood). The lot shows how many cars are waiting for a title."),
    ("Reports and taxes (Pro)", "Profit by month, average days to sell, capital tied up, spending by vendor, and a tax-year summary PDF for your preparer. CSV export is free."),
]


def home():
    feats = "".join(f"<li><b>{e(t)}.</b> {e(d)}</li>" for t, d in FEATURES)
    faqs = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in FAQS[:5])
    body = f"""
<section class="hero"><img src="icon.png" alt="Lotsheet app icon: a windshield with a yellow grease-pencil dollar sign" width="120" height="120">
<h1>Know what every car really made</h1>
<p class="lead">{e(SUMMARY)}</p></section>
<section><h2>Built from what dealers complain about</h2>
<p>We read 1,844 App Store reviews of 36 dealer, inventory, VIN and bill-of-sale apps (December 2026). The most common
complaints in the 672 one-to-three-star reviews were crashes (100), forced log-outs and daily re-logins (50), photo
uploads that take hours or fail (50), VIN scanners that freeze (35) and records that disappear (25). Lotsheet is built
so none of those can happen to you.</p>
<ul class="features">{feats}</ul></section>
<section><h2>Pricing</h2>
<p><b>Free:</b> up to 3 cars in stock at once, unlimited sold history, VIN decode, costs, photos, profit, documents, the state counter, CSV export and backups.</p>
<p><b>Lotsheet Pro:</b> $12.99 a month or $99.99 a year (US), each with a 1-week free trial: unlimited cars, iCloud sync between iPhone and iPad, reports and a tax-year summary, spreadsheet import. <a href="pricing.html">Pricing details</a>.</p></section>
<section><h2>Guides</h2><ul>
<li><a href="state-private-sale-limits.html">How many cars can you sell without a dealer license? (every state, sourced)</a></li>
<li><a href="car-flip-profit-calculator.html">Car flip profit calculator</a></li>
<li><a href="how-to-track-reconditioning-costs.html">How to track reconditioning costs</a></li>
<li><a href="bill-of-sale-and-ftc-buyers-guide.html">Bill of sale and the FTC Buyers Guide, explained</a></li>
<li><a href="vin-check-digit.html">How the VIN check digit works</a></li>
<li><a href="car-flipping-apps-compared.html">Car flipping and dealer apps compared</a></li></ul></section>
<section><h2>Questions</h2>{faqs}<p><a href="faq.html">All questions</a></p></section>
"""
    page("index.html", f"{NAME}: Car Flipper and Small Dealer App for iPhone and iPad",
         "Car flipping and used-car dealer app: VIN scan offline, every cost and receipt, profit per car, title tracking, bill of sale, FTC Buyers Guide, your state's sales limit.",
         body, schema=[APP_SCHEMA, faq_schema(FAQS[:5]),
                       {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE}], kind="website")


def pricing():
    body = f"""
<h1>Lotsheet pricing</h1>
<p>Prices in the US App Store; other countries see Apple's local prices before buying. Checked {CHECKED}.</p>
<div class="scroll"><table><thead><tr><th>Plan</th><th>Price</th><th>What it includes</th></tr></thead><tbody>
<tr><td>Free</td><td>$0</td><td>Up to 3 cars in stock at once; unlimited sold history; VIN scan and decode; purchase, fees, expenses and receipts; photos; profit per car; title tracking; bill of sale and FTC Buyers Guide; state sales counter; CSV export; backup files and daily snapshots</td></tr>
<tr><td>Lotsheet Pro Monthly</td><td>$12.99 a month</td><td>Everything free, plus unlimited cars in stock, iCloud sync between iPhone and iPad, reports and tax-year summary, spreadsheet (CSV) import. 1-week free trial.</td></tr>
<tr><td>Lotsheet Pro Yearly</td><td>$99.99 a year</td><td>The same as monthly, about $8.33 a month. 1-week free trial.</td></tr>
</tbody></table></div>
<h2>No data held hostage</h2>
<p>If Pro ends, every car, expense, photo and document stays viewable, editable and exportable. Only adding a fourth car in stock, iCloud sync, reports and import wait until you subscribe again.</p>
<h2>How subscriptions work</h2>
<p>Subscriptions are billed by Apple and renew automatically unless cancelled at least 24 hours before the period ends (Settings › your name › Subscriptions). The paywall shows the date a trial would end before you start it. See the <a href="terms.html">Terms of Service</a>.</p>
<h2>Compared with other apps</h2>
<p>For reference, Car Dealer Tracker lists Pro at $24.49 a month or $189 a year, and dealer-management suites cost small lots $129 to $199 a month (Frazer). See <a href="car-flipping-apps-compared.html">the comparison</a>.</p>
"""
    offers = {"@context": "https://schema.org", "@type": "Product", "name": "Lotsheet Pro", "brand": {"@type": "Brand", "name": NAME},
              "description": "Unlimited cars, iCloud sync, reports and import for Lotsheet.",
              "offers": APP_SCHEMA["offers"][1:]}
    page("pricing.html", "Lotsheet Pricing: Free for 3 Cars, Pro $12.99/Month or $99.99/Year",
         "Lotsheet is free for 3 cars in stock with documents and exports; Pro is $12.99 a month or $99.99 a year with a 1-week trial. Your records are never locked.",
         body, schema=[offers], crumb=[("Pricing", "pricing.html")])


def faq():
    body = "<h1>Lotsheet questions</h1>" + "".join(f"<h2>{e(q)}</h2><p>{e(a)}</p>" for q, a in FAQS)
    page("faq.html", "Lotsheet FAQ: Accounts, VIN Scanning, Pricing, Documents, State Limits",
         "Answers about Lotsheet: no account, offline VIN decoding, pricing, what happens if Pro ends, bill of sale, the FTC Buyers Guide and state sales limits.",
         body, schema=[faq_schema(FAQS)], crumb=[("FAQ", "faq.html")])


def legal():
    for slug, title, desc in [("terms", "Lotsheet Terms of Service", "Lotsheet's terms of use and subscription terms, including Apple's standard EULA."),
                              ("privacy", "Lotsheet Privacy Policy", "Lotsheet collects no data: no account, no Lotsheet server, no analytics, no tracking."),
                              ("support", "Lotsheet Support", "Get help with Lotsheet by email: laddothis@gmail.com, answered by a person.")]:
        body = (SRC / "pages" / f"{slug}.body.html").read_text()
        body = body.replace('<span class="email">laddothis at gmail dot com</span>', f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
        page(f"{slug}.html", title, desc, body, crumb=[(title.replace("Lotsheet ", ""), f"{slug}.html")])


# ---------------------------------------------------------------- states

def state_slug(name):
    return "states/" + re.sub(r"[^a-z]+", "-", name.lower()).strip("-") + ".html"


def states():
    rules = json.loads((SRC / "data" / "states.json").read_text())
    rows = []
    for s in rules:
        slug = state_slug(s["name"])
        allowed = "—" if s["allowed"] is None else str(s["allowed"])
        window = WINDOW.get(s["window"] or "", "—")
        status = s["rule"] if s["rule"] else "Not verified yet"
        rows.append(f'<tr><td><a href="{slug}">{e(s["name"])}</a></td><td>{allowed}</td><td>{e(window)}</td><td>{e(status)}</td></tr>')
        state_page(s, slug)
    verified = sum(1 for s in rules if s["verified"])
    body = f"""
<h1>How many cars can you sell a year without a dealer license?</h1>
<p>Updated {CHECKED}. Most states treat someone who sells more than a few vehicles in a year as a dealer who needs a
license; selling without one is often called curbstoning. The table gives each state's number, the window it's counted
over and the rule in one sentence; each state's page cites the statute or agency page it comes from. {verified} of 51
jurisdictions are verified; the rest are marked and carry no number.</p>
<p><b>Allowed</b> is the most sales that stay under the rule. Many rules also require the cars to be titled in your
name, or to have been bought for personal use: read the cited rule. This is a summary, not legal advice.</p>
<h2>Federal rules for everyone</h2>
<ul><li><b>FTC Used Car Rule</b> (<a href="{FTC_RULE}">16 CFR Part 455</a>): anyone who has sold five or more used vehicles in the previous 12 months is a dealer under the Rule and must display a Buyers Guide on each used vehicle offered to consumers.</li>
<li><b>Odometer disclosure</b> (<a href="{ODOMETER_RULE}">49 CFR Part 580</a>): the seller discloses the mileage on the title at transfer; model years 2010 and older are exempt 10 years after January 1 of the model year, 2011 and newer after 20 years (§580.17).</li></ul>
<h2>By state</h2>
<div class="scroll"><table><thead><tr><th>State</th><th>Allowed</th><th>Window</th><th>Rule</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p>Lotsheet counts your sales against your state's rule and warns one sale before the limit.</p>
"""
    article = {"@context": "https://schema.org", "@type": "Article", "headline": "How many cars can you sell a year without a dealer license?",
               "datePublished": UPDATED_ISO, "dateModified": UPDATED_ISO, "author": {"@type": "Organization", "name": NAME},
               "publisher": {"@type": "Organization", "name": NAME}}
    page("state-private-sale-limits.html", "How Many Cars Can You Sell Without a Dealer License? Every State, Sourced",
         "Each state's limit on car sales before a dealer license is required: the number, the window and the statute or agency page, plus the FTC Used Car Rule.",
         body, schema=[article], crumb=[("State limits", "state-private-sale-limits.html")])


def state_page(s, slug):
    name = s["name"]
    title = f"How Many Cars Can You Sell in {name} Without a Dealer License?"
    src = f'<a href="{e(s["url"])}">{e(s["citation"])}</a>' if s.get("url") else None
    federal = f"""<h2>Federal rules that apply in {e(name)} too</h2>
<ul><li>The FTC Used Car Rule (<a href="{FTC_RULE}">16 CFR Part 455</a>) treats anyone who has sold five or more used vehicles in the previous 12 months as a dealer, who must put a Buyers Guide on each used car offered to consumers. See <a href="../bill-of-sale-and-ftc-buyers-guide.html">the Buyers Guide explained</a>.</li>
<li>Federal odometer disclosure goes on the title at transfer (<a href="{ODOMETER_RULE}">49 CFR Part 580</a>).</li></ul>"""
    if s["allowed"] is not None:
        window = WINDOW[s["window"]]
        answer = (f"In {name}, you can sell up to {s['allowed']} vehicle{'s' if s['allowed'] != 1 else ''} in {window} "
                  f"without a dealer license. {s['rule']} Source: {s['citation']}, checked {CHECKED}.")
        desc = (f"{name}: up to {s['allowed']} car sales in {window} without a dealer license ({s['citation']}). "
                f"Checked {CHECKED}, plus the federal FTC Used Car Rule.")
        lead = f"""<p class="answer"><b>Short answer: {s['allowed']} in {e(window)}.</b> {e(s['rule'])}</p>
<p>Source: {src}, read on {CHECKED}. Laws change and many rules also require the vehicles to be titled in your name or
bought for personal use, so read the cited rule and check with the state if you're close to the number.</p>"""
    elif s["verified"]:
        answer = f"{s['rule']} Source: {s['citation']}, checked {CHECKED}."
        desc = (f"{name} sets no fixed number of car sales before a dealer license is required ({s['citation']}). "
                f"What that means for flippers, checked {CHECKED}.")
        lead = f"""<p class="answer"><b>Short answer: {name} sets no fixed number.</b> {e(s['rule'])}</p>
<p>Source: {src}, read on {CHECKED}.</p>"""
    else:
        answer = (f"Lotsheet hasn't verified {name}'s number yet. Federally, selling five or more used vehicles in 12 months "
                  f"makes you a dealer under the FTC Used Car Rule (16 CFR Part 455).")
        desc = f"{name}'s dealer-license sales limit isn't verified by Lotsheet yet; the federal FTC Used Car Rule applies at 5 sales in 12 months."
        lead = f"""<p class="answer"><b>We haven't verified {e(name)}'s number yet.</b> We only publish a number after reading it
in the state's statute or an official agency page. Until then, check with {e(name)}'s motor vehicle agency before you sell
several cars in a year.</p>"""
    faqs = [(f"How many cars can you sell in {name} without a dealer license?", answer)]
    body = f"""<h1>{e(title)}</h1>{lead}
<h2>How Lotsheet helps</h2>
<p>Pick {e(name)} in Lotsheet and it counts your retail sales in the rule's window, warns one sale before the limit
and shows the citation. Wholesale sales to a licensed dealer can be left out of the count. {'' if s['allowed'] is not None else 'You can set your own number.'}</p>
{federal}
<p><a href="../state-private-sale-limits.html">All states</a></p>"""
    article = {"@context": "https://schema.org", "@type": "Article", "headline": title, "datePublished": UPDATED_ISO,
               "dateModified": UPDATED_ISO, "author": {"@type": "Organization", "name": NAME},
               "publisher": {"@type": "Organization", "name": NAME}}
    page(slug, title + (" (Sourced)" if s["verified"] else ""), desc, body,
         schema=[article, faq_schema(faqs)], crumb=[("State limits", "state-private-sale-limits.html"), (name, slug)])


# ---------------------------------------------------------------- guides

def howto(name, steps, desc):
    return {"@context": "https://schema.org", "@type": "HowTo", "name": name, "description": desc,
            "step": [{"@type": "HowToStep", "position": i + 1, "name": n, "text": t} for i, (n, t) in enumerate(steps)]}


def article(headline):
    return {"@context": "https://schema.org", "@type": "Article", "headline": headline, "datePublished": UPDATED_ISO,
            "dateModified": UPDATED_ISO, "author": {"@type": "Organization", "name": NAME},
            "publisher": {"@type": "Organization", "name": NAME}}


def calculator():
    steps = [("Add up the cost basis", "Purchase price + auction, title, transport and registration fees + every reconditioning expense."),
             ("Add the holding cost", "Days on the lot times what a day costs you (insurance, lot space, the money tied up). Optional."),
             ("Subtract from the net sale", "Sale price minus the costs of selling (listing fees, commissions)."),
             ("Read the result", "Profit = net sale − cost basis − holding cost. Return on cost = profit ÷ cost basis. Break-even = cost basis + holding cost.")]
    body = f"""
<h1>Car flip profit calculator</h1>
<p>Work out the real profit on a flipped car: what you paid, every fee and repair, the days it sat, and what you sold it for.</p>
<form id="calc" class="calc">
<label>Purchase price ($) <input name="buy" inputmode="decimal" value="5000"></label>
<label>Fees: auction, title, transport, registration ($) <input name="fees" inputmode="decimal" value="450"></label>
<label>Reconditioning: parts, labor, detailing, tires ($) <input name="recon" inputmode="decimal" value="900"></label>
<label>Days on the lot <input name="days" inputmode="numeric" value="21"></label>
<label>Holding cost per day ($) <input name="perday" inputmode="decimal" value="10"></label>
<label>Sale price ($) <input name="sale" inputmode="decimal" value="7800"></label>
<label>Costs of selling: listing fees, commission ($) <input name="salecosts" inputmode="decimal" value="50"></label>
</form>
<p id="result" class="answer" aria-live="polite">With the example numbers: cost basis $6,350, holding cost $210, profit $1,190, return on cost 19%, break-even $6,560.</p>
<h2>How the calculation works</h2>
<ol>{''.join(f'<li><b>{e(n)}.</b> {e(t)}</li>' for n, t in steps)}</ol>
<h2>Worked example</h2>
<div class="scroll"><table><tbody>
<tr><td>Purchase price</td><td>$5,000</td></tr><tr><td>Fees</td><td>$450</td></tr><tr><td>Reconditioning</td><td>$900</td></tr>
<tr><td><b>Cost basis</b></td><td><b>$6,350</b></td></tr><tr><td>Holding cost (21 days × $10)</td><td>$210</td></tr>
<tr><td>Sale price − costs of selling</td><td>$7,800 − $50 = $7,750</td></tr>
<tr><td><b>Profit</b></td><td><b>$7,750 − $6,350 − $210 = $1,190</b></td></tr><tr><td>Return on cost</td><td>$1,190 ÷ $6,350 ≈ 19%</td></tr>
<tr><td>Break-even price</td><td>$6,350 + $210 = $6,560</td></tr></tbody></table></div>
<p>Lotsheet does this for every car as you add costs, shows the break-even while the car is listed, and totals profit by month and year.
Holding cost is an estimate and isn't part of the tax-year summary.</p>
<script src="calculator.js"></script>
"""
    page("car-flip-profit-calculator.html", "Car Flip Profit Calculator: Cost Basis, Holding Cost, Break-Even, ROI",
         "Calculate the real profit on a flipped car: purchase price, fees, reconditioning, days on the lot and sale price, with break-even and return on cost.",
         body, schema=[howto("Calculate the profit on a flipped car", steps, "Profit, return on cost and break-even for a car you bought to resell.")],
         crumb=[("Guides", "guides.html"), ("Profit calculator", "car-flip-profit-calculator.html")])


def recon():
    steps = [("Record the purchase the day you buy", "Price, date, where you bought it, and the fees: buyer or auction fee, title, transport, registration, any tax you paid."),
             ("Log every expense against the car", "Parts, labor, detailing, body work, tires, transport. Note the vendor so you can see where the money goes."),
             ("Keep the receipt with the expense", "Photograph it when you pay. A receipt attached to the car is what a tax preparer or a partner asks for."),
             ("Watch the break-even while it's listed", "Cost so far plus what each day costs you; price above it."),
             ("Close the car out when it sells", "Sale price, costs of selling, buyer. The profit is then final and counts toward your month and year.")]
    body = f"""
<h1>How to track reconditioning costs on a flipped car</h1>
<p>Reconditioning is where a flip's profit leaks away: a $40 part here, a detail there, a tow nobody wrote down. The fix
is to attach every cost to the car it belongs to, when you pay it.</p>
<ol>{''.join(f'<li><b>{e(n)}.</b> {e(t)}</li>' for n, t in steps)}</ol>
<h2>What to count in a car's cost</h2>
<ul><li><b>Cost basis</b> = purchase price + fees + every reconditioning expense. That's what the car cost you.</li>
<li><b>Holding cost</b> (optional): insurance, lot space and the money tied up, per day. It's an estimate, so keep it separate from recorded costs.</li>
<li><b>Capital tied up</b> = the cost basis of every car you haven't sold yet.</li></ul>
<h2>Spreadsheet or app?</h2>
<p>A spreadsheet works until you have several cars in recon at once, receipts in a glovebox and a partner asking for the
numbers. Lotsheet keeps each expense on its car with the receipt photo (read on the device to fill in the amount and
date), remembers your vendors, and imports an existing spreadsheet (Pro). Try the <a href="car-flip-profit-calculator.html">profit calculator</a>.</p>
"""
    page("how-to-track-reconditioning-costs.html", "How to Track Reconditioning Costs on a Flipped Car (Step by Step)",
         "Track every reconditioning cost on a flipped car: purchase and fees, parts and labor by vendor, receipts, holding cost, break-even and the final profit.",
         body, schema=[howto("Track reconditioning costs on a flipped car", steps, "Attach every cost to the car it belongs to.")],
         crumb=[("Guides", "guides.html"), ("Reconditioning costs", "how-to-track-reconditioning-costs.html")])


def documents():
    body = f"""
<h1>Bill of sale and the FTC Buyers Guide, explained</h1>
<p>Two documents travel with most used-car sales by small sellers. This guide says what each is for and what the
federal rules require. Checked {CHECKED} against the eCFR; your state may require more.</p>
<h2>The FTC Buyers Guide</h2>
<ul>
<li><b>Who needs it:</b> the FTC Used Car Rule (<a href="{FTC_RULE}">16 CFR Part 455</a>) defines a dealer as anyone who sells or offers a used vehicle after selling or offering five or more used vehicles in the previous twelve months (§455.1(d)(3)).</li>
<li><b>What it requires:</b> before offering a used vehicle to a consumer, the dealer displays a Buyers Guide on it, readable on both sides (§455.2(a)).</li>
<li><b>Wording:</b> it must match the Rule exactly, printed in black ink on white stock at least 11 by 7¼ inches (§455.2(a)(2)).</li>
<li><b>As is, or implied warranties only:</b> mark "As Is - No Dealer Warranty", or, where state law limits as-is sales, use the "Implied Warranties Only" version (§455.2(b)(1)).</li>
<li><b>A dealer warranty:</b> if you offer one, state whether it's Full or Limited, the percentage of labor and parts you pay, the systems covered and the duration (§455.2(b)(2)).</li>
<li><b>The back:</b> lists major defects that may occur, your name and address, and who to contact for complaints after the sale.</li>
</ul>
<p>The FTC's own plain-language guide: <a href="{FTC_DEALERS_GUIDE}">Dealer's Guide to the Used Car Rule</a>.</p>
<h2>The bill of sale</h2>
<p>A bill of sale records who sold what to whom, for how much and when. A useful one has:</p>
<ul>
<li>the seller and the buyer (names and addresses);</li>
<li>the vehicle (year, make, model, body, color, VIN);</li>
<li>the odometer reading;</li>
<li>the price and any other lines (fees, trade-in, deposit), the total and how it was paid;</li>
<li>an as-is clause if the car is sold as is;</li>
<li>both signatures and the date.</li>
</ul>
<p>Many states publish their own form; use it where one is required.</p>
<h2>Odometer disclosure goes on the title</h2>
<p>Federal law puts the mileage disclosure on the title itself at transfer, with the seller's certification that the
reading is the actual mileage, exceeds the odometer's mechanical limits, or is not the actual mileage
(<a href="{ODOMETER_RULE}">49 CFR 580.5</a>). Model years 2010 and older are exempt 10 years after January 1 of the
model year; 2011 and newer after 20 years (§580.17).</p>
<h2>In Lotsheet</h2>
<p>Lotsheet makes both documents from the car's record:
<ul>
<li><b>Bill of sale:</b> buyer and seller sign with a finger, with any number of price lines and the odometer certification;</li>
<li><b>Buyers Guide:</b> As Is, Implied Warranties Only or a dealer warranty, in the Rule's wording, front and back.</li>
</ul>
Lotsheet also tells you when your 12-month sales reach five.</p>
"""
    page("bill-of-sale-and-ftc-buyers-guide.html", "Bill of Sale and FTC Buyers Guide for Used Car Sales, Explained",
         "When the FTC Used Car Rule's Buyers Guide is required (5 sales in 12 months), what it must say, what a vehicle bill of sale needs, and odometer disclosure.",
         body, schema=[article("Bill of sale and the FTC Buyers Guide, explained")],
         crumb=[("Guides", "guides.html"), ("Bill of sale and Buyers Guide", "bill-of-sale-and-ftc-buyers-guide.html")])


def vin():
    body = f"""
<h1>How the VIN check digit works</h1>
<p>The ninth character of a 17-character VIN is a check digit. It lets an app (or you) catch a mistyped or misread VIN
before it goes on a bill of sale. The rule is in <a href="{VIN_RULE}">49 CFR Part 565</a>, §565.15.</p>
<ol>
<li><b>Turn letters into numbers:</b> A=1 B=2 C=3 D=4 E=5 F=6 G=7 H=8, J=1 K=2 L=3 M=4 N=5 P=7 R=9, S=2 T=3 U=4 V=5 W=6 X=7 Y=8 Z=9. Digits keep their value. I, O and Q are never used.</li>
<li><b>Multiply each position by its weight:</b> 8, 7, 6, 5, 4, 3, 2, 10, 0, 9, 8, 7, 6, 5, 4, 3, 2 (the check digit's own position weighs 0).</li>
<li><b>Add the products and divide by 11.</b> The remainder is the check digit; a remainder of 10 is written X.</li>
</ol>
<h2>Example: 1HGCM82633A004352</h2>
<p>Values 1,8,7,3,4,8,2,6,(3),3,1,0,0,4,3,5,2 times the weights give 8+56+42+15+16+24+4+60+0+27+8+0+0+20+12+15+4 = 311.
311 ÷ 11 = 28 remainder 3, and the ninth character is 3: the VIN checks out. NHTSA's decoder agrees ("Check Digit (9th position) is correct").</p>
<h2>The model year is in position 10</h2>
<p>Letters A to Y (skipping I, O, Q, U, Z) and digits 1 to 9 code the year. For cars and light trucks, a letter in
position 7 means the 2010–2039 cycle and a digit means 1980–2009 (§565.15, note to Table VI): "3" with a digit in
position 7 is 2003; "D" with a letter is 2013.</p>
<h2>Many imports don't use it</h2>
<p>The check digit is required for vehicles built for the North American market. If it doesn't match on an imported car,
look again at the VIN rather than assuming it's wrong. Lotsheet checks the digit as you type or scan, decodes the year
and maker offline, and asks <a href="{VPIC}">NHTSA's free vPIC decoder</a> for the rest when you're online.</p>
"""
    steps = [("Convert letters to numbers", "Use the transliteration table in 49 CFR 565.15."),
             ("Weight each position", "Multiply by 8,7,6,5,4,3,2,10,0,9,8,7,6,5,4,3,2."),
             ("Divide the sum by 11", "The remainder is the check digit; 10 is written X.")]
    page("vin-check-digit.html", "How the VIN Check Digit Works (49 CFR 565), With an Example",
         "Check a VIN's 9th-position check digit by hand: the letter values, position weights and mod-11 rule from 49 CFR 565.15, with a worked example and model-year codes.",
         body, schema=[howto("Check a VIN's check digit", steps, "The 49 CFR 565.15 check-digit calculation."), article("How the VIN check digit works")],
         crumb=[("Guides", "guides.html"), ("VIN check digit", "vin-check-digit.html")])


def compare():
    rows = "".join(f"<tr><td>{e(n)}</td><td>{e(p)}</td><td>{e(d)}</td><td>{e(r)}</td></tr>" for n, p, d, r in COMPETITORS)
    body = f"""
<h1>Car flipping and small-dealer apps compared</h1>
<p>What each app's App Store page lists, checked {CHECKED} (US). Prices change; check the App Store before you buy.
We only state what the listings and our review research show.</p>
<div class="scroll"><table><thead><tr><th>App</th><th>Price (as listed)</th><th>What the listing says</th><th>US ratings</th></tr></thead>
<tbody><tr><td><b>Lotsheet</b></td><td>Free for 3 cars in stock; Pro $12.99/month or $99.99/year, 1-week trial</td>
<td>No account; VIN check digit and offline decode; costs and receipts; profit per car; bill of sale with two signatures; FTC Buyers Guide; state sales limit with citations; iPhone and iPad.</td><td>coming soon</td></tr>
{rows}</tbody></table></div>
<h2>Dealer-management suites and their phone apps</h2>
<p>Licensed lots often use a dealer-management system (DealerCenter, Frazer, AutoManager and others) with a companion
phone app. Frazer charges $129 a month for desktop and $199 hosted. In the 672 one-to-three-star App Store reviews of 36
dealer, inventory, VIN and bill-of-sale apps we read in December 2026, the most common complaints were:</p>
<ul><li>crashes (100 reviews);</li>
<li>forced log-outs and daily re-logins (50);</li>
<li>photo uploads that take hours or fail (50);</li>
<li>VIN scanners that freeze (35);</li>
<li>records that disappear (25).</li></ul>
<p>Lotsheet was built to avoid each one: no login, everything saved on the device first, photos stored instantly, and VIN decoding without a signal.</p>
<h2>Which one fits</h2>
<ul><li><b>A licensed lot that needs credit applications, a website and lead management:</b> a dealer-management suite.</li>
<li><b>A team of several people sharing one account:</b> Car Dealer Tracker's listing offers a Dealership tier.</li>
<li><b>Bilingual paperwork:</b> Deelary lists English and Spanish documents.</li>
<li><b>A flipper or a one- to three-person lot that wants the numbers, the paperwork and the state limit on a phone, with no account:</b> that's what Lotsheet is for.</li></ul>
"""
    page("car-flipping-apps-compared.html", "Car Flipping Apps Compared: Lotsheet, Car Dealer Tracker, Deelary, LotMargin, Flipodo",
         "Prices and features of car flipping and small-dealer apps as listed on the App Store (December 2026), and what dealers complain about in DMS phone apps.",
         body, schema=[article("Car flipping and small-dealer apps compared")],
         crumb=[("Guides", "guides.html"), ("Apps compared", "car-flipping-apps-compared.html")])


def guides_index():
    items = [("state-private-sale-limits.html", "How many cars can you sell without a dealer license? Every state, sourced"),
             ("car-flip-profit-calculator.html", "Car flip profit calculator"),
             ("how-to-track-reconditioning-costs.html", "How to track reconditioning costs"),
             ("bill-of-sale-and-ftc-buyers-guide.html", "Bill of sale and the FTC Buyers Guide, explained"),
             ("vin-check-digit.html", "How the VIN check digit works"),
             ("car-flipping-apps-compared.html", "Car flipping and small-dealer apps compared")]
    body = "<h1>Guides for car flippers and small dealers</h1><ul>" + "".join(f'<li><a href="{u}">{e(t)}</a></li>' for u, t in items) + "</ul>"
    page("guides.html", "Guides for Car Flippers and Small Used-Car Dealers",
         "Sourced guides: state dealer-license limits, a flip profit calculator, reconditioning costs, bill of sale and FTC Buyers Guide, and the VIN check digit.",
         body, crumb=[("Guides", "guides.html")])


# ---------------------------------------------------------------- files

def write_all():
    for old in list(ROOT.glob("*.html")) + list((ROOT / "states").glob("*.html")):
        old.unlink()
    home(); pricing(); faq(); legal(); states(); calculator(); recon(); documents(); vin(); compare(); guides_index()
    page("404.html", "Page not found | Lotsheet", "This page doesn't exist. Go to Lotsheet's home page.",
         '<h1>Page not found</h1><p><a href="/lotsheet-site/index.html">Go to the home page</a>.</p>', robots="noindex,follow")
    (ROOT / "states").mkdir(exist_ok=True)
    for path, doc in pages.items():
        (ROOT / path).write_text(doc)
    indexable = [p for p in pages if p != "404.html"]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{BASE}{'' if p == 'index.html' else p}</loc><lastmod>{UPDATED_ISO}</lastmod></url>\n" for p in sorted(indexable))
        + "</urlset>\n")
    bots = ["*", "Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
            "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended",
            "CCBot", "DuckAssistBot"]
    (ROOT / "robots.txt").write_text("".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {BASE}sitemap.xml\n")
    (ROOT / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY + "\n")
    # Google Search Console ownership file (coderalert0 account); must stay published.
    (ROOT / "googlebcd67451a2e45ce3.html").write_text("google-site-verification: googlebcd67451a2e45ce3.html")
    guides = [(t, u) for t, u, _ in llms_full if "/states/" not in u]
    (ROOT / "llms.txt").write_text(f"# {STORE_NAME}\n\n> {SUMMARY}\n\n## Pages\n\n" + "".join(f"- [{t}]({u})\n" for t, u in guides)
        + f"\n## State pages\n\n- [Every state's dealer-license sales limit]({BASE}state-private-sale-limits.html) (one page per state under {BASE}states/)\n"
        + f"\nContact: {EMAIL}\n")
    (ROOT / "llms-full.txt").write_text(f"# {STORE_NAME}\n\n{SUMMARY}\n\n" + "\n\n".join(f"# {t}\nURL: {u}\n\n{x}" for t, u, x in llms_full) + "\n")
    (ROOT / "img").mkdir(exist_ok=True)
    icon = SRC / "art" / "icon-1024.png"
    for size, out in [(180, "icon.png"), (32, "favicon-32.png"), (512, "img/icon-512.png")]:
        subprocess.run(["sips", "-Z", str(size), str(icon), "--out", str(ROOT / out)], capture_output=True, check=True)
    # Social card: the icon on the brand teal, 1200 × 630.
    subprocess.run(["sips", "-Z", "460", str(icon), "--out", str(ROOT / "img" / "og.png")], capture_output=True, check=True)
    subprocess.run(["sips", "--padToHeightWidth", "630", "1200", "--padColor", "0A5C7A", str(ROOT / "img" / "og.png")], capture_output=True, check=True)
    shutil.copy(SRC / "calculator.js", ROOT / "calculator.js")
    print(f"built {len(pages)} pages ({len(indexable)} in the sitemap)")


if __name__ == "__main__":
    write_all()
