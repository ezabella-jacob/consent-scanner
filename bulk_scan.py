import json, os, time
from scan_consent import scan_consent

SITES = [
    "https://www.theguardian.com", "https://www.lemonde.fr", "https://www.spiegel.de",
    "https://www.bbc.com", "https://www.nytimes.com", "https://www.washingtonpost.com",
    "https://www.reuters.com", "https://www.bloomberg.com", "https://www.forbes.com",
    "https://www.cnbc.com", "https://www.huffpost.com", "https://www.independent.co.uk",
    "https://www.telegraph.co.uk", "https://elpais.com", "https://www.corriere.it",
    "https://www.repubblica.it", "https://www.lefigaro.fr", "https://www.bild.de",
    "https://www.welt.de", "https://www.thehindu.com", "https://www.ndtv.com",
    "https://indianexpress.com", "https://www.news18.com", "https://www.hindustantimes.com",
    "https://www.ikea.com", "https://www.zalando.com", "https://www.asos.com",
    "https://www.otto.de", "https://www.bol.com", "https://www.ebay.com",
    "https://www.etsy.com", "https://www.aliexpress.com", "https://www.hm.com",
    "https://www.zara.com", "https://www.decathlon.fr", "https://www.mediamarkt.de",
    "https://www.fnac.com", "https://www.wired.com", "https://techcrunch.com",
    "https://www.theverge.com", "https://medium.com", "https://github.com",
    "https://stackoverflow.com", "https://www.reddit.com", "https://www.spotify.com",
    "https://www.imdb.com", "https://www.tripadvisor.com", "https://www.booking.com",
    "https://www.skyscanner.net", "https://www.airbnb.com", "https://www.wikipedia.org",
    "https://www.mozilla.org", "https://www.python.org", "https://www.espn.com",
    "https://www.skysports.com", "https://www.marca.com", "https://www.kicker.de",
    "https://www.lequipe.fr", "https://www.allbirds.com", "https://www.paulgraham.com",
]

OUT = "bulk_results.jsonl"
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        done.add(json.loads(line)["url"])

for url in SITES:
    if url in done:
        continue
    try:
        r = scan_consent(url)
    except Exception as e:
        r = {"url": url, "error": type(e).__name__}
    with open(OUT, "a") as f:
        f.write(json.dumps(r) + "\n")
    status = r.get("error") or ("banner" if r["banner_found"] else "no banner")
    print(url, "->", status)
    time.sleep(3)