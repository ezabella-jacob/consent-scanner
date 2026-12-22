import json, time
from scan_consent import scan_consent

SKIP = {"https://www.zalando.com"}
OUT = "bulk_results_v2.jsonl"

redo = []
for line in open("bulk_results.jsonl"):
    r = json.loads(line)
    if r["url"] in SKIP:
        continue
    if r.get("error") or r.get("banner_found") is False:
        redo.append(r["url"])

done = set()
try:
    for line in open(OUT):
        done.add(json.loads(line)["url"])
except FileNotFoundError:
    pass

print(len(redo), "sites to redo,", len(done), "already done")

for url in redo:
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