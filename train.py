import numpy as np, pandas as pd
from scipy.sparse import hstack, csr_matrix
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import GroupShuffleSplit

d = pd.read_csv("dataset.csv")
d["stem"] = d["name"].str.lower().str.replace(r"\d+", "#", regex=True)

split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
tr, te = next(split.split(d, groups=d["stem"]))
train, test = d.iloc[tr], d.iloc[te]

vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5))

def retention(df):
    r = df["retention_days"]
    return csr_matrix(np.c_[np.log1p(r.fillna(0)), r.isna()])

X_train = hstack([vec.fit_transform(train["name"]), retention(train)])
X_test = hstack([vec.transform(test["name"]), retention(test)])

base = DummyClassifier(strategy="most_frequent").fit(X_train, train["label"])
print("baseline accuracy:", round(base.score(X_test, test["label"]), 3))

model = LogisticRegression(max_iter=1000, class_weight="balanced")
model.fit(X_train, train["label"])
print(classification_report(test["label"], model.predict(X_test)))