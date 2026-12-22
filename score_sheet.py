import csv

key = {row["name"]: row["model_label"] for row in csv.DictReader(open("label_key.csv", encoding="utf-8"))}
right = total = skipped = 0
wrong = []
for row in csv.DictReader(open("label_sheet.csv", encoding="utf-8")):
    mine = row["true_label"].strip().capitalize()
    if mine in ("", "Skip"):
        skipped += 1
        continue
    total += 1
    if mine == key[row["name"]]:
        right += 1
    else:
        wrong.append((row["name"], key[row["name"]], mine))

print(f"labeled: {total}, skipped: {skipped}, model correct: {right} ({right / total:.0%})")
print("mistakes (name, model said, you said):")
for w in wrong:
    print("  ", w)