# Lotsheet website (local only)

The site for **Lotsheet** (App Store name "Car Flipper: Lotsheet"). Built locally; the owner decides whether to
publish it (create the `lotsheet-site` GitHub repo, push, and turn on Pages from main, root, which serves
https://coderalert0.github.io/lotsheet-site/: the Terms and Privacy URLs the app links). No repo or publishing has
been done.

```
python3 -I src/build.py     # writes every page, sitemap.xml, robots.txt, llms.txt, llms-full.txt, icons, img/og.png
python3 -I src/check.py     # links and anchors resolve; title, description, canonical, Open Graph and JSON-LD on every
                            # page (JSON-LD parses); unique titles/descriptions; alt text; footer links; sitemap = indexable pages
```

Standard library only (plus macOS `sips` for the icon sizes and the 1200 × 630 social card). Edit only `src/` and
`style.css`; everything else in the root is generated.

## What's here

| Page | Schema (JSON-LD) |
|---|---|
| `index.html`: features, pricing, guides, FAQ | MobileApplication with three Offers, Organization, WebSite, FAQPage |
| `pricing.html`, `faq.html`, `support.html`, `privacy.html`, `terms.html` (takes in Apple's standard EULA) | Product/Offers, FAQPage, BreadcrumbList |
| `state-private-sale-limits.html` + `states/<state>.html` (51 pages) | Article, FAQPage, BreadcrumbList |
| `car-flip-profit-calculator.html` (works without JavaScript: formula and worked example; `calculator.js` makes the form live) | HowTo |
| `how-to-track-reconditioning-costs.html` | HowTo |
| `bill-of-sale-and-ftc-buyers-guide.html` | Article |
| `vin-check-digit.html` | HowTo, Article |
| `car-flipping-apps-compared.html` (only what App Store listings and our review research show, dated) | Article |
| `guides.html`, `404.html` (noindex) | BreadcrumbList |

- **Footer on every page:** Privacy Policy, Terms of Service, Support and the support email
  (`mailto:laddothis@gmail.com`), plus the App Store slot ("Coming soon to the App Store" until `APP_ID` is set in
  `src/build.py`).
- **robots.txt** allows every crawler, naming Googlebot, Bingbot, GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot,
  Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User, Google-Extended, Applebot(-Extended), CCBot and
  DuckAssistBot.
- **IndexNow:** the key is in `src/indexnow-key.txt` and served as `<key>.txt` at the root. After publishing, the
  owner can ping `https://api.indexnow.org/indexnow?url=<page>&key=<key>`.
- **Sources:**
  - `src/data/states.json` is a copy of the app's sourced table (`LotsheetKit/Resources/states.json`); copy it again
    when the app's table changes.
  - `src/content.py` holds the FAQ and the competitor facts, each with its check date.
- **Art:** `src/art/icon-1024.png` is the app's drawn icon.
