import re
import pandas as pd

d = pd.read_csv("open-cookie-database.csv")
d = d.rename(columns={
    "Cookie / Data Key name": "name", "Domain": "domain", "Category": "label",
    "Retention period": "retention", "Wildcard match": "wildcard",
})
d = d[["name", "domain", "label", "retention", "wildcard"]]

# keep the 3 big classes, drop empty names
d = d[d["label"].isin(["Functional", "Marketing", "Analytics"])]
d = d.dropna(subset=["name"]).drop_duplicates(subset=["name", "label"])

# same name labeled two different ways = ambiguous, remove
n_labels = d.groupby("name")["label"].nunique()
conflicts = n_labels[n_labels > 1].index
print("names with conflicting labels:", len(conflicts))
d = d[~d["name"].isin(conflicts)].drop_duplicates(subset="name")

UNITS = {"second": 1/86400, "minute": 1/1440, "hour": 1/24,
         "day": 1, "week": 7, "month": 30, "year": 365}

def to_days(text):
    if not isinstance(text, str):
        return None
    t = text.lower()
    if "session" in t:
        return 0
    m = re.search(r"(\d+(?:\.\d+)?)\s*(second|minute|hour|day|week|month|year)", t)
    if m:
        return float(m.group(1)) * UNITS[m.group(2)]
    return None

d["retention_days"] = d["retention"].apply(to_days)

print(d["label"].value_counts())
print("retention parsed:", d["retention_days"].notna().mean().round(2))
print(d[d["retention_days"].isna()]["retention"].value_counts().head(8))
d.to_csv("dataset.csv", index=False)
print("saved", len(d), "rows")