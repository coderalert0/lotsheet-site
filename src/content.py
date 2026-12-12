"""Page content for Lotsheet's site. Every fact here comes from the app's research (lotsheet-app/docs/competitors.md,
pricing.md, spec.md) with the date it was checked, or from the primary source linked next to it."""

CHECKED = "December 12, 2026"

FTC_RULE = "https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-455"
ODOMETER_RULE = "https://www.ecfr.gov/current/title-49/subtitle-B/chapter-V/part-580"
VIN_RULE = "https://www.ecfr.gov/current/title-49/subtitle-B/chapter-V/part-565"
VPIC = "https://vpic.nhtsa.dot.gov/api/"
FTC_DEALERS_GUIDE = "https://www.ftc.gov/business-guidance/resources/dealers-guide-used-car-rule"

FAQS = [
    ("What is Lotsheet?",
     "Lotsheet is an iPhone and iPad app for people who buy used cars, recondition them and resell them. It keeps each "
     "car's VIN, purchase price, fees, reconditioning expenses with receipt photos, photos, title status and buyer, "
     "and shows the profit per car, per month and per year."),
    ("Do I need an account?",
     "No. Lotsheet has no account and no server. Your records are saved on your device as you go, with a daily "
     "snapshot of the last 14 days and a backup file you can keep anywhere. Lotsheet Pro syncs your iPhone and iPad "
     "through your own iCloud."),
    ("Does the VIN scanner work without a signal?",
     "Yes. Lotsheet reads the door-jamb barcode or the windshield plate with Apple's Live Text scanner, checks the VIN's "
     "check digit and decodes the model year and maker on the device. When you're online, NHTSA's free decoder fills in "
     "the model, trim and engine."),
    ("How much does Lotsheet cost?",
     "Lotsheet is free for up to 3 cars in stock at once, with unlimited sold history, documents, CSV export and "
     "backups. Lotsheet Pro is $12.99 a month or $99.99 a year in the US, each with a 1-week free trial, and adds "
     "unlimited cars, iCloud sync, reports and spreadsheet import."),
    ("What happens to my data if I stop paying?",
     "Nothing is locked. Every car, expense, photo and document stays viewable, editable and exportable on the free "
     "plan; only adding a fourth car in stock, iCloud sync, reports and import wait for Pro."),
    ("Can Lotsheet make a bill of sale and the FTC Buyers Guide?",
     "Yes. The bill of sale has both parties' finger signatures, any number of price lines, the odometer reading with "
     "its federal certification and an optional as-is clause. The Buyers Guide uses the wording of the FTC Used Car "
     "Rule (16 CFR Part 455), front and back, ready to print."),
    ("How many cars can I sell without a dealer license?",
     "It depends on your state: for example 2 in any 12 months in Florida, 4 a calendar year in Texas, and 5 a calendar "
     "year in New York. Lotsheet counts your sales against your state's rule, with the statute cited. See the state "
     "guide for every state."),
    ("Does Lotsheet work on iPad?",
     "Yes. On iPad the lot sits beside the selected car, and every screen works in landscape."),
]

COMPETITORS = [
    # name, prices as listed on the App Store page (Dec 12 2026), what the listing says, ratings
    ("Car Dealer Tracker: Profit", "Pro $24.49/month or $189/year; Dealership $49/month or $490/year; weekly $3.99",
     "Free for up to 2 vehicles. Inventory, recon costs, sales, buyer follow-ups; a voice assistant that "
     "\"requires an account and AI credits\".", "11 ratings"),
    ("Deelary: Car Dealer Manager", "$8.99/month or $49.99/year",
     "Bill of sale, FTC Buyers Guide and odometer statement in English or Spanish; receipts read on the device; "
     "Marketplace listing text.", "4 ratings"),
    ("Car Dealer Profit, LotMargin", "$79.99/year",
     "Two active vehicles free; records stay on the device with no account; partner splits; PDF and CSV reports.",
     "no ratings yet"),
    ("Flipodo: Car Profit Tracker", "$29.99 once (lifetime)",
     "3 vehicles free; receipt scanning on the device; CSV import; no account.", "no ratings yet"),
]
