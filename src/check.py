#!/usr/bin/env python3
"""Fails if the built site has a broken internal link, a page without its title, description, canonical, Open Graph tags
or parseable JSON-LD, a duplicate title or description, an image without alt text, a footer without the Privacy, Terms
and support-email links, or a sitemap that misses an indexable page. Also checks robots.txt, llms files and the IndexNow
key.   python3 -I src/check.py"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://coderalert0.github.io/lotsheet-site/"
PREFIX = "/lotsheet-site/"
errors = []


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""; self.in_title = False; self.in_ld = False; self.ld = []; self.buf = ""
        self.meta = {}; self.canonical = None; self.links = []; self.ids = set(); self.imgs_without_alt = 0; self.h1 = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.add(a["id"])
        if tag == "title": self.in_title = True
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key: self.meta[key] = a.get("content", "")
        elif tag == "link" and a.get("rel") == "canonical": self.canonical = a.get("href")
        elif tag == "script" and a.get("type") == "application/ld+json": self.in_ld = True; self.buf = ""
        elif tag == "a" and a.get("href"): self.links.append(a["href"])
        elif tag in ("link", "script") and (a.get("href") or a.get("src")): self.links.append(a.get("href") or a.get("src"))
        elif tag == "img":
            self.links.append(a.get("src", ""))
            if not a.get("alt"): self.imgs_without_alt += 1
        if tag == "h1": self.h1 += 1

    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
        if tag == "script" and self.in_ld: self.in_ld = False; self.ld.append(self.buf)

    def handle_data(self, data):
        if self.in_title: self.title += data
        if self.in_ld: self.buf += data


def types(obj):
    if isinstance(obj, dict):
        out = [obj.get("@type")] if "@type" in obj else []
        for v in obj.values(): out += types(v)
        return out
    if isinstance(obj, list): return [t for x in obj for t in types(x)]
    return []


html_files = sorted(p for p in ROOT.rglob("*.html") if "src" not in p.parts and not p.name.startswith("google"))
seen_titles, seen_desc, indexable, parsed = {}, {}, [], {}
for f in html_files:
    rel = f.relative_to(ROOT).as_posix()
    p = Page(); p.feed(f.read_text()); parsed[rel] = p
    t = p.title.strip(); d = p.meta.get("description", "")
    if not t: errors.append(f"{rel}: no title")
    if not d: errors.append(f"{rel}: no description")
    if len(d) > 320: errors.append(f"{rel}: description {len(d)} chars")
    if t in seen_titles: errors.append(f"{rel}: title duplicates {seen_titles[t]}")
    if d in seen_desc: errors.append(f"{rel}: description duplicates {seen_desc[d]}")
    seen_titles[t] = rel; seen_desc[d] = rel
    want = BASE + ("" if rel == "index.html" else rel)
    if p.canonical != want: errors.append(f"{rel}: canonical {p.canonical} != {want}")
    for k in ("og:title", "og:description", "og:url", "og:image", "twitter:card"):
        if k not in p.meta: errors.append(f"{rel}: no {k}")
    if p.h1 != 1: errors.append(f"{rel}: {p.h1} h1 elements")
    if p.imgs_without_alt: errors.append(f"{rel}: {p.imgs_without_alt} image(s) without alt")
    page_types = []
    for block in p.ld:
        try: page_types += types(json.loads(block))
        except json.JSONDecodeError as ex: errors.append(f"{rel}: JSON-LD doesn't parse ({ex})")
    if rel != "404.html" and not p.ld: errors.append(f"{rel}: no JSON-LD")
    if rel == "index.html":
        for need in ("MobileApplication", "Offer", "Organization", "FAQPage"):
            if need not in page_types: errors.append(f"index.html: JSON-LD lacks {need}")
    elif rel != "404.html" and "BreadcrumbList" not in page_types: errors.append(f"{rel}: no BreadcrumbList")
    if rel.startswith("states/") and not {"Article", "FAQPage"} <= set(page_types): errors.append(f"{rel}: state page schema")
    text = f.read_text()
    for need in ('privacy.html">Privacy Policy', 'terms.html">Terms of Service', 'href="mailto:laddothis@gmail.com'):
        if need not in text: errors.append(f"{rel}: footer lacks {need}")
    if "Coming soon to the App Store" not in text and "apps.apple.com" not in text: errors.append(f"{rel}: no App Store slot")
    if 'content="index' in text: indexable.append(rel)

# Internal links and anchors.
for rel, p in parsed.items():
    here = (ROOT / rel).parent
    for href in p.links:
        if not href or href.startswith(("http://", "https://", "mailto:", "tel:", "data:")): continue
        path, _, anchor = href.partition("#")
        if not path:
            target_rel = rel
        elif path.startswith(PREFIX):
            target_rel = path[len(PREFIX):] or "index.html"
        else:
            target_rel = (here / path).resolve().relative_to(ROOT.resolve()).as_posix()
        if not (ROOT / target_rel).exists(): errors.append(f"{rel}: broken link {href}"); continue
        if anchor and target_rel in parsed and anchor not in parsed[target_rel].ids: errors.append(f"{rel}: missing anchor {href}")

# Sitemap lists every indexable page, and only those.
locs = {el.text for el in ET.parse(ROOT / "sitemap.xml").getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
want_locs = {BASE + ("" if r == "index.html" else r) for r in indexable}
for missing in sorted(want_locs - locs): errors.append(f"sitemap misses {missing}")
for extra in sorted(locs - want_locs): errors.append(f"sitemap lists a non-indexable or missing page {extra}")

robots = (ROOT / "robots.txt").read_text()
for bot in ("Googlebot", "Bingbot", "GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended"):
    if f"User-agent: {bot}\nAllow: /" not in robots: errors.append(f"robots.txt doesn't allow {bot}")
if "Sitemap: " + BASE + "sitemap.xml" not in robots: errors.append("robots.txt: no sitemap line")
for f in ("llms.txt", "llms-full.txt", "404.html"):
    if not (ROOT / f).exists() or (ROOT / f).stat().st_size < 50: errors.append(f"{f} missing or empty")
key = (ROOT / "src" / "indexnow-key.txt").read_text().strip()
if (ROOT / f"{key}.txt").read_text().strip() != key: errors.append("IndexNow key file doesn't hold its key")
guide = parsed.get("state-private-sale-limits.html")
if guide is None or sum(1 for h in guide.links if h.startswith("states/")) != 51: errors.append("state guide doesn't link 51 state pages")

print("\n".join(errors) or f"ok: {len(html_files)} pages, {len(locs)} in the sitemap, every link and JSON-LD block checked")
sys.exit(1 if errors else 0)
