import csv, json, random
from label import label_cookie

results = {}
for path in ["bulk_results.jsonl", "bulk_results_v2.jsonl"]:
    try:
        for line in open(path):
            r = json.loads(line)
            results[r["url"]] = r
    except FileNotFoundError:
        pass

seen = {}
for r in results.values():
    if not r.get("banner_found"):
        continue
    for c in r["new_cookies"]:
        name = c["name"]
        if name in seen:
            continue
        label, source = label_cookie(name)
        if source == "model" and label != "Unknown":
            seen[name] = (c["domain"], label, r["url"])

print(len(seen), "model-labeled unique cookie names available")

random.seed(42)
picked = random.sample(sorted(seen), min(50, len(seen)))

with open("label_sheet.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "domain", "site", "true_label"])
    for n in picked:
        w.writerow([n, seen[n][0], seen[n][2], ""])

with open("label_key.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "model_label"])
    for n in picked:
        w.writerow([n, seen[n][1]])

print("wrote label_sheet.csv (fill in true_label) and label_key.csv (don't open yet)")