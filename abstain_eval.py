import numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline

d = pd.read_csv("dataset.csv")
d["stem"] = d["name"].str.lower().str.replace(r"\d+", "#", regex=True)

splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
tr, te = next(splitter.split(d, groups=d["stem"]))
train, test = d.iloc[tr], d.iloc[te]

model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)),
    LogisticRegression(max_iter=1000, class_weight="balanced"),
)
model.fit(train["name"], train["label"])

proba = model.predict_proba(test["name"])
pred = model.classes_[proba.argmax(axis=1)]
conf = proba.max(axis=1)
correct = pred == test["label"].values

for t in [0.0, 0.4, 0.5, 0.6, 0.7]:
    keep = conf >= t
    if keep.sum() == 0:
        print(f"threshold {t}: nothing kept")
        continue
    print(f"threshold {t}: coverage {keep.mean():.2f}, accuracy on covered {correct[keep].mean():.3f}")