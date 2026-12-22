import numpy as np, pandas as pd
from scipy.sparse import hstack, csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold

d = pd.read_csv("dataset.csv")
d["stem"] = d["name"].str.lower().str.replace(r"\d+", "#", regex=True)

def retention(df):
    r = df["retention_days"]
    return csr_matrix(np.c_[np.log1p(r.fillna(0)), r.isna()])

def run(use_retention):
    accs, f1s = [], []
    for tr, te in GroupKFold(n_splits=5).split(d, groups=d["stem"]):
        train, test = d.iloc[tr], d.iloc[te]
        vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5))
        Xtr, Xte = vec.fit_transform(train["name"]), vec.transform(test["name"])
        if use_retention:
            Xtr = hstack([Xtr, retention(train)])
            Xte = hstack([Xte, retention(test)])
        m = LogisticRegression(max_iter=1000, class_weight="balanced")
        m.fit(Xtr, train["label"])
        pred = m.predict(Xte)
        accs.append((pred == test["label"]).mean())
        f1s.append(f1_score(test["label"], pred, average="macro"))
    print(f"retention={use_retention}: acc {np.mean(accs):.3f} +/- {np.std(accs):.3f}, macro-F1 {np.mean(f1s):.3f}")

run(False)
run(True)