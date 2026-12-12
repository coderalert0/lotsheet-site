#!/usr/bin/env python3
"""Checks the built site: every page has a title and description, internal links and the support line resolve, terms
link Apple's standard EULA, and the state guide lists all 51 jurisdictions.  python3 -I src/check.py"""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
bad = []
pages = sorted(ROOT.glob("*.html"))
for p in pages:
    t = p.read_text()
    if "<title>" not in t or 'name="description"' not in t: bad.append(f"{p.name}: title/description")
    if "laddothis at gmail dot com" not in t: bad.append(f"{p.name}: support line")
    for href in re.findall(r'href="([^"#:]+\.(?:html|css|png))"', t):
        if not (ROOT / href).exists(): bad.append(f"{p.name}: broken link {href}")
if "apple.com/legal/internet-services/itunes/dev/stdeula" not in (ROOT / "terms.html").read_text(): bad.append("terms: no EULA")
g = (ROOT / "state-private-sale-limits.html").read_text()
if g.count("<tr><td>") != 51: bad.append(f"guide: {g.count('<tr><td>')} rows")
print("\n".join(bad) or f"ok: {len(pages)} pages")
sys.exit(1 if bad else 0)
