"""Experimento independente com estimadores do Scikit-learn."""
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from nltk.tokenize import wordpunct_tokenize
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

from triage.domain import normalize
from triage.inference import load


def benchmark() -> None:
    """Compara em validação sem reutilizar o teste reservado da versão publicada."""
    data = pd.read_csv("data/tickets.csv")
    text = data.title + " " + data.description
    train = data.family < 14
    valid = data.family.between(14, 16)
    features = FeatureUnion([
        ("word", TfidfVectorizer(preprocessor=normalize, tokenizer=wordpunct_tokenize,
                                 token_pattern=None, ngram_range=(1, 2), min_df=3)),
        ("char", TfidfVectorizer(preprocessor=normalize, analyzer="char_wb",
                                 ngram_range=(3, 5), min_df=4)),
    ])
    best = -1.
    for estimator, grid in [
        (DummyClassifier(strategy="most_frequent"), {}),
        (LogisticRegression(max_iter=500), {"model__C": [.5, 2]}),
        (MultinomialNB(), {"model__alpha": [.05, .5]}),
        (LinearSVC(random_state=42), {"model__C": [.5, 2]}),
    ]:
        pipeline = Pipeline([("features", features), ("model", estimator)])
        search = GridSearchCV(pipeline, grid, cv=GroupKFold(3), scoring="f1_macro")
        search.fit(text[train], data.category[train], groups=data.family[train])
        predicted = search.predict(text[valid])
        score = f1_score(data.category[valid], predicted, average="macro")
        print(estimator, score, search.best_params_)
        if score > best:
            best = score
            joblib.dump(search.best_estimator_, "data/experiment.joblib")
            restored = joblib.load("data/experiment.joblib")
            np.testing.assert_array_equal(restored.predict(text[valid]), predicted)
            labels = np.unique(data.category)
            matrix = confusion_matrix(data.category[valid], predicted, labels=labels)
            print(classification_report(data.category[valid], predicted, zero_division=0))
    plt.figure(figsize=(12, 10))
    sns.heatmap(matrix, annot=True, fmt="d", xticklabels=labels, yticklabels=labels)
    plt.tight_layout()
    plt.savefig("data/validation.png")
    joblib.dump(load(), "data/triage-v1.joblib", compress=3)
    if joblib.load("data/triage-v1.joblib") != load():
        raise ValueError("Modelo divergente após serialização")


if __name__ == "__main__":
    benchmark()
