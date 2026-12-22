import glob, json
from collections import Counter
import joblib, pandas as pd

THRESHOLD = 0.5

db = pd.read_csv("dataset.csv")
exact = dict(zip(db["name"], db["label"]))
prefixes = [(n, l) for n, l, w in zip(db["name"], db["label"], db["wildcard"]) if w == 1]
model = joblib.load("model.joblib")

def label_cookie(name):
    if name in exact:
        return exact[name], "lookup"
    for p, l in prefixes:
        if name.startswith(p):
            return l, "lookup"
    proba = model.predict_proba([name])[0]
    if proba.max() < THRESHOLD:
        return "Unknown", "model"
    return model.classes_[proba.argmax()], "model"

if __name__ == "__main__":
    for path in sorted(glob.glob("consent_*.json")):
        r = json.load(open(path))
        if not r["banner_found"]:
            continue
        results = [label_cookie(c["name"]) for c in r["new_cookies"]]
        print(path)
        print("  labels :", dict(Counter(l for l, s in results)))
        print("  sources:", dict(Counter(s for l, s in results)))