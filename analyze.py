import json, statistics
from collections import Counter
from label import label_cookie

SKIP = {"https://www.zalando.com"}
results = {}
for path in ["bulk_results.jsonl", "bulk_results_v2.jsonl"]:
    try:
        for line in open(path):
            r = json.loads(line)
            results[r["url"]] = r
    except FileNotFoundError:
        pass

for u in SKIP:
    results.pop(u, None)

rows = list(results.values())
failed = [r for r in rows if r.get("error")]
ok = [r for r in rows if not r.get("error")]
banner = [r for r in ok if r["banner_found"]]
nobanner = [r for r in ok if not r["banner_found"] and "cookies_before" in r]

print("sites:", len(rows), "| failed:", len(failed), "| banner:", len(banner), "| no banner:", len(nobanner))

print()
print("BANNER SITES (before -> after Accept)")
for r in sorted(banner, key=lambda r: -r["cookies_after"]):
    n_dom = len(r["new_third_party_domains"])
    print(f'{r["url"]:38} cookies {r["cookies_before"]:3} -> {r["cookies_after"]:3}   new 3rd-party domains: {n_dom}')
print("median cookies before:", statistics.median(r["cookies_before"] for r in banner))
print("median cookies after :", statistics.median(r["cookies_after"] for r in banner))
print("median new 3rd-party domains:", statistics.median(len(r["new_third_party_domains"]) for r in banner))

print()
print("NO-BANNER SITES (nothing to click)")
print("median cookies on load:", statistics.median(r["cookies_before"] for r in nobanner))
print("median 3rd-party domains on load:", statistics.median(r["third_party_before"] for r in nobanner))
top = sorted(nobanner, key=lambda r: -r["cookies_before"])[:5]
for r in top:
    print(f'   {r["url"]:38} cookies {r["cookies_before"]:3}  3rd-party domains {r["third_party_before"]}')

print()
print("LABELS for cookies added by Accept")
labels, sources = Counter(), Counter()
for r in banner:
    for c in r["new_cookies"]:
        l, s = label_cookie(c["name"])
        labels[l] += 1
        sources[s] += 1
total = sum(labels.values())
for l, n in labels.most_common():
    print(f"   {l:12} {n:5}  {n / total:.0%}")
print("sources:", dict(sources))