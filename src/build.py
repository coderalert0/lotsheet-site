#!/usr/bin/env python3
"""Builds Lotsheet's site from src/ into the folder root (GitHub Pages can serve it from main once the owner publishes
it; it is local only for now). Standard library only, plus macOS `sips` for the icon sizes.

    python3 -I src/build.py && python3 -I src/check.py

Pages: index (written here), support, privacy and terms (src/pages/*.body.html), and the guide
state-private-sale-limits.html, generated from src/data/states.json (a copy of the app's own table, with each state's
citation and source link). Also: 404.html, sitemap.xml, robots.txt, llms.txt, icon.png and favicon-32.png.
Set APP_ID once the App Store record exists; until then the pages say "Coming soon to the App Store".
"""
import html
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE = "https://coderalert0.github.io/lotsheet-site/"
APP_ID = ""
APP = f"https://apps.apple.com/us/app/id{APP_ID}" if APP_ID else ""
NAME = "Lotsheet"
STORE_NAME = "Car Flipper: Lotsheet"
UPDATED = "December 12, 2026"
DESCRIPTION = ("Lotsheet is the back office for car flippers and small used-car lots on iPhone and iPad: VIN scan, every cost "
               "and receipt, profit per car, title tracking, bill of sale, FTC Buyers Guide and your state's sales limit.")

def page(title, body, description=DESCRIPTION, path=""):
    cta = (f'<a class="button" href="{APP}">Download on the App Store</a>' if APP
           else '<span class="soon">Coming soon to the App Store</span>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{BASE}{path}"><link rel="icon" href="favicon-32.png"><link rel="apple-touch-icon" href="icon.png">
<link rel="stylesheet" href="style.css"></head>
<body><header><a class="brand" href="index.html"><img src="icon.png" alt="" width="36" height="36">{NAME}</a>
<nav><a href="state-private-sale-limits.html">State limits</a><a href="support.html">Support</a></nav></header>
<main>{body}</main>
<footer><p>{cta}</p><p><a href="privacy.html">Privacy</a> · <a href="terms.html">Terms</a> · <a href="support.html">Support</a> · <span class="email">laddothis at gmail dot com</span></p>
<p class="fine">Lotsheet is a record-keeping tool, not legal or tax advice. Not affiliated with the FTC, NHTSA or any state DMV.</p></footer>
<script src="site.js"></script></body></html>
"""

HOME = f"""
<section class="hero"><img src="icon.png" alt="{NAME} app icon" width="120" height="120">
<h1>Know what every car really made.</h1>
<p class="lead">{html.escape(DESCRIPTION)}</p></section>
<section><h2>Built from what dealers complain about</h2>
<p>We read 1,844 App Store reviews of the dealer and inventory apps small lots use today. The worst complaints were lost
records, forced log-outs, photo uploads that take hours and VIN scanners that freeze. Lotsheet answers each one:</p>
<ul>
<li><b>Nothing to sign in to.</b> No account, no server. Every change saves on your device instantly, with a daily snapshot and a backup file you can keep anywhere.</li>
<li><b>VIN in seconds, even with no signal.</b> Scan the door-jamb barcode or the windshield plate; the check digit is verified, and the year and maker decode offline. Online, NHTSA fills in the model, trim and engine.</li>
<li><b>Every dollar on the car.</b> Purchase price, auction, title and transport fees, reconditioning with receipt photos read on the device, days on the lot, holding cost, break-even and profit.</li>
<li><b>Your state's limit, counted.</b> Many states cap how many cars you can sell without a dealer license. Lotsheet counts your sales against your state's rule, with its citation. <a href="state-private-sale-limits.html">See the rules</a>.</li>
<li><b>Paperwork on the phone.</b> A bill of sale both of you sign with a finger, and the FTC Buyers Guide in the Rule's exact wording, ready to print or send.</li>
<li><b>Photos that stay put.</b> Camera with a grid, keep-shooting, drag to reorder, make the cover, share or save.</li>
<li><b>iPhone and iPad.</b> List beside detail on iPad, landscape everywhere, and iCloud sync between them with Pro.</li>
</ul></section>
<section><h2>Free and Pro</h2>
<p><b>Free:</b> up to 3 cars in stock, unlimited sold history, VIN decode, costs, photos, profit, documents, the state counter, CSV export and backups.</p>
<p><b>Lotsheet Pro:</b> unlimited cars, iCloud sync, reports and a tax-year summary, spreadsheet import. $12.99 a month or $99.99 a year in the US, each with a 1-week free trial. Your records are never locked: if Pro ends, you keep viewing, editing and exporting everything.</p></section>
"""

WINDOW = {"rolling12": "any 12 months", "calendar": "calendar year", "fiscalJuly": "fiscal year (July–June)"}

def guide():
    states = json.loads((SRC / "data" / "states.json").read_text())
    rows = []
    for s in states:
        allowed = "—" if s["allowed"] is None else str(s["allowed"])
        window = WINDOW.get(s["window"] or "", "—")
        rule = html.escape(s["rule"] or "Not verified yet: check with the state's DMV.")
        src = (f'<a href="{html.escape(s["url"])}">{html.escape(s["citation"])}</a>' if s["url"] else "—")
        rows.append(f"<tr><td>{html.escape(s['name'])}</td><td>{allowed}</td><td>{window}</td><td>{rule}</td><td>{src}</td></tr>")
    verified = sum(1 for s in states if s["verified"])
    return f"""
<h1>How many cars can you sell without a dealer license?</h1>
<p>Updated {UPDATED}. Most states treat someone who sells more than a few vehicles a year as a dealer who needs a license
(selling without one is often called "curbstoning"). The table gives each state's number, the window it's counted over,
and the statute or agency page it comes from. {verified} of 51 jurisdictions are verified; the rest are marked and carry no number.</p>
<p><b>"Allowed"</b> is the most sales that stay under the rule. Many rules also require the cars to be titled in your name,
or to have been bought for personal use; read the cited rule. This is a summary, not legal advice: check with your DMV.</p>
<h2>Federal rules for everyone</h2>
<ul><li><b>FTC Used Car Rule</b> (<a href="https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-455">16 CFR Part 455</a>): anyone who has sold five or more used vehicles in the previous 12 months is a "dealer" under the Rule and must display a Buyers Guide on each used vehicle offered to consumers.</li>
<li><b>Odometer disclosure</b> (<a href="https://www.ecfr.gov/current/title-49/subtitle-B/chapter-V/part-580">49 CFR Part 580</a>): the seller discloses the mileage on the title at transfer. Model years 2010 and older are exempt once transferred 10 or more years after January 1 of the model year; 2011 and newer after 20 years (§580.17).</li></ul>
<h2>By state</h2>
<div class="scroll"><table><thead><tr><th>State</th><th>Allowed</th><th>Window</th><th>Rule</th><th>Source</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p>Lotsheet counts your sales against your state's rule and warns one sale before the limit.</p>
"""

def main():
    pages = {
        "index.html": page(f"{NAME}: Car Flipper and Small Dealer Back Office for iPhone and iPad", HOME, path=""),
        "terms.html": page(f"{NAME} Terms of Use", (SRC / "pages" / "terms.body.html").read_text(), "Lotsheet's terms of use and subscription terms.", "terms.html"),
        "privacy.html": page(f"{NAME} Privacy Policy", (SRC / "pages" / "privacy.body.html").read_text(), "Lotsheet collects no data: no account, no server, no analytics.", "privacy.html"),
        "support.html": page(f"{NAME} Support", (SRC / "pages" / "support.body.html").read_text(), "Get help with Lotsheet.", "support.html"),
        "state-private-sale-limits.html": page("How Many Cars Can You Sell Without a Dealer License? State Limits, Sourced", guide(),
            "Each state's private-sale limit before a dealer license is required, with the statute or agency source.", "state-private-sale-limits.html"),
        "404.html": page("Page not found", '<h1>Page not found</h1><p><a href="index.html">Go to the home page</a>.</p>', path="404.html"),
    }
    for name, text in pages.items():
        (ROOT / name).write_text(text)
    urls = [p for p in pages if p != "404.html"]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{BASE}{'' if u == 'index.html' else u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
    (ROOT / "llms.txt").write_text(f"# {STORE_NAME}\n\n> {DESCRIPTION}\n\n- [State private-sale limits]({BASE}state-private-sale-limits.html)\n- [Support]({BASE}support.html)\n- [Privacy]({BASE}privacy.html)\n- [Terms]({BASE}terms.html)\n")
    for size, out in [(180, "icon.png"), (32, "favicon-32.png")]:
        subprocess.run(["sips", "-Z", str(size), str(SRC / "art" / "icon-1024.png"), "--out", str(ROOT / out)], capture_output=True, check=True)
    print("built", len(pages), "pages")

if __name__ == "__main__":
    main()
