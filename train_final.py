import joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

d = pd.read_csv("dataset.csv")
model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)),
    LogisticRegression(max_iter=1000, class_weight="balanced"),
)
model.fit(d["name"], d["label"])
joblib.dump(model, "model.joblib")
print("saved model trained on", len(d), "names")