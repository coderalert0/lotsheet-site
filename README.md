# Lotsheet website (local only)

The site for **Lotsheet** (App Store name "Car Flipper: Lotsheet"). Local only: the owner creates the
`lotsheet-site` GitHub repository and turns on Pages (main, root) at release, which serves
https://coderalert0.github.io/lotsheet-site/ — the Terms and Privacy URLs the app already links.

```
python3 -I src/build.py && python3 -I src/check.py
```

Edit only `src/`, `style.css` and `site.js`; every `.html`, `sitemap.xml`, `robots.txt`, `llms.txt`, `icon.png` and
`favicon-32.png` in the root is generated. `src/data/states.json` is a copy of the app's state table
(`LotsheetKit/Resources/states.json`); copy it again when the app's table changes. `src/art/icon-1024.png` is the
app's drawn icon (replace both if the owner designs a new one). Set `APP_ID` in `src/build.py` once the App Store
record exists.

| Page | Use |
|---|---|
| `index.html` | home |
| `support.html` | App Store Support URL |
| `privacy.html` | App Store Privacy Policy URL (app: Settings and paywall) |
| `terms.html` | Terms of Use (app: Settings and paywall); takes in Apple's standard EULA |
| `state-private-sale-limits.html` | sourced guide: each state's private-sale limit |
