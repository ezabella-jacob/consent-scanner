import statistics
from scan_consent import scan_consent

SITES = [
    "https://www.spiegel.de",
    "https://www.theguardian.com",
    "https://www.lemonde.fr",
    "https://www.ikea.com",
]
RUNS = 3

for url in SITES:
    after = []
    new_doms = []
    for i in range(RUNS):
        try:
            r = scan_consent(url)
        except Exception as e:
            print(url, "run", i + 1, "failed:", type(e).__name__)
            continue
        if not r["banner_found"]:
            print(url, "no banner")
            break
        after.append(r["cookies_after"])
        new_doms.append(len(r["new_third_party_domains"]))
    if after:
        print(url)
        print("   cookies after Accept, runs:", after, "median:", statistics.median(after))
        print("   new third-party domains, runs:", new_doms, "median:", statistics.median(new_doms))