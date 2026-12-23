# Consent Scanner

See what happens when you click **Accept** on a website's cookie banner.

Paste a URL. The tool loads the site in a headless browser, records the cookies and third-party requests before consent, clicks Accept, records again, and shows what the click caused. Each new cookie is labeled Functional, Analytics or Marketing.

<!-- Replace these with your real screenshot filenames from the docs folder -->
![Guardian scan](docs/guardian.png)
![IKEA scan](docs/ikea.png)
![No banner detected](docs/wikipedia.png)

## What it does

1. **Scan** (Playwright): loads the page, waits, records every cookie and every third-party domain contacted.
2. **Consent diff**: finds the Accept button (including inside iframes, in English, German, French, Spanish and Italian), clicks it, waits, and records again. Cookies and domains that appear only after the click are the result.
3. **Label** (database lookup + classifier): each new cookie name is looked up in the Open Cookie Database (exact and wildcard match). Names not in the database go to a classifier, which answers only when it is reasonably confident and otherwise returns "Unknown".
4. **Serve** (FastAPI + a single HTML page): `/scan` runs the pipeline; the page shows before/after counts, a purpose breakdown and a table of cookies.

## Run it locally

Windows PowerShell shown; adapt the activate line on macOS/Linux.

```
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn playwright tldextract pandas scikit-learn joblib
playwright install chromium
```

Download `open-cookie-database.csv` from the [Open Cookie Database](https://github.com/jkwakman/Open-Cookie-Database) (check its license) and put it in the project folder. Then:

```
python build_dataset.py
python train_final.py
uvicorn api:app --port 8000
```

Open http://127.0.0.1:8000. Do not use `--reload` on Windows; it can break Playwright.

Scripts: `scan.py` (single page, before consent), `scan_consent.py` (before/after diff), `bulk_scan.py` and `rescan_missed.py` (batch scans), `analyze.py` (summary numbers), `evaluate.py` and `abstain_eval.py` (classifier evaluation), `make_sheet.py` and `score_sheet.py` (hand-check of live cookies).

## Findings

Scanned 59 popular sites (mostly news and shopping) from an Indian IP in headless Chromium, one run per site, on 21-22 December 2026. 2 scans failed.

| | Sites |
|---|---|
| Consent banner detected and accepted | 12 |
| No banner detected from this location | 45 |
| Scan failed | 2 |

**Sites with a detectable banner (n = 12):** median cookies went from 8.5 before Accept to 125.5 after, and a median of 57 new third-party domains appeared. The spread is large: Bild went from 12 to 244 cookies (130 new domains), Otto from 7 to 30, IKEA from 2 to 7.

**Cookies added by Accept (1,159 entries across those 12 sites):** 63% labeled Marketing, 13% Functional, 5% Analytics, 19% Unknown. About 60% of labels came from the database and 40% from the classifier.

**Sites with no banner detected (n = 45):** median 3 cookies and 2 third-party domains on load, but a few loaded a lot with nothing to click: Hindustan Times (241 cookies, 154 third-party domains), HuffPost (217 / 146), The Independent (158 / 109), Indian Express (117 / 72), Wired (108 / 66). Many sites only show banners to EU/UK visitors, so this is an observation about what loads for an Indian IP, not a statement about compliance.

**Run-to-run variation (3 repeat scans, cookies after Accept):**

| Site | Runs |
|---|---|
| Spiegel | 86, 83, 75 |
| The Guardian | 105, 138, 135 |
| Le Monde | 137, 98, 104 |
| IKEA | 7, 7, 7 |

Ad-heavy sites varied by about 1.3-1.4x between runs, and earlier scans of Spiegel ranged from 47 to 140, so single-site counts are approximate. Sites without ad auctions were stable.

## Classifier

- **Data:** Open Cookie Database, cleaned to 2,240 unique cookie names in three classes (Functional 990, Marketing 856, Analytics 394). Names with conflicting labels were dropped; Security, Necessary and Personalization were too small to use.
- **Model:** TF-IDF on character n-grams (2-5) of the cookie name, logistic regression with balanced class weights.
- **Evaluation:** 5-fold cross-validation grouped by cookie-name family (digits replaced by `#`, so `KRTBCOOKIE_80` and `KRTBCOOKIE_377` never land on opposite sides of a split). Accuracy **73.3% ± 0.5%**, macro-F1 0.71, against about 44% for always guessing Functional. Adding cookie lifetime as a feature did not help (73.4%), so the final model uses the name only.
- **Abstaining:** at a confidence threshold of 0.5, the model answers about 61% of unseen names with 83.5% accuracy on those it answers (single 80/20 split, about 450 test names).
- **Live-scan check:** on 40 cookies from the scans (model answered, not in the database), the model agreed with my labels on 35 (88%). [Verify before publishing: these labels were AI-assisted and I checked them myself.] The sample is small (roughly ±10 points), skews toward Marketing (always guessing Marketing would score about 70%), and excludes 10 cookies I could not label.

## Limitations

- One location (India), one headless browser, one run per site. Consent banners often depend on the visitor's location, so many sites showed no banner.
- The 12 banner sites are popular sites I picked, not a random sample of the web.
- Cookie counts are entries, so the same name set by several ad domains counts several times.
- Banner detection is text matching on button labels. Banners with unusual wording are missed, and a click may not accept everything (Le Figaro's 3 to 9 cookies looks suspiciously low).
- The classifier sees only the cookie name, so it struggles with short names (`b`, `V`, `cu`) and can label two versions of the same cookie differently.
- Observations only: this tool reports what loaded. It cannot tell you whether a site is legally compliant.
- The API checks that submitted addresses are public, rate-limits and caches results, but it is a student project. A real deployment should run scans in an isolated container with no access to internal networks.

## Credits

- [Open Cookie Database](https://github.com/jkwakman/Open-Cookie-Database) for cookie names and categories.
- Playwright, FastAPI, scikit-learn, tldextract.
- Similar existing tools: Blacklight (The Markup), Webbkoll and commercial cookie checkers. This project is an independent implementation and does not claim to be the first.
