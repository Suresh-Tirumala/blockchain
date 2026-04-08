import os
from functools import lru_cache

import pandas as pd
from sklearn.ensemble import VotingClassifier
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn import svm
from sklearn.tree import ExtraTreeClassifier

from django.conf import settings


LABELS = {
    0: "Packet Drop",
    1: "Packet Hijacking",
}


def training_dataset_path():
    return os.path.join(settings.BASE_DIR, "IIoT_Network_Datasets.csv")


def load_training_dataset():
    dataset = pd.read_csv(training_dataset_path(), encoding="latin-1")
    dataset = dataset.copy()
    dataset["Results"] = dataset["attack"].apply(lambda value: 0 if int(value) == 0 else 1)
    dataset["pid"] = dataset["pid"].astype(str)
    return dataset


def _build_prediction_estimators():
    return [
        ("naive_bayes", MultinomialNB()),
        ("svm", svm.LinearSVC()),
        ("logistic", LogisticRegression(max_iter=1000, random_state=42, solver="lbfgs")),
    ]


def _split_dataset(features, labels):
    stratify = labels if getattr(labels, "nunique", lambda: 0)() > 1 else None
    return train_test_split(
        features,
        labels,
        test_size=0.20,
        random_state=42,
        stratify=stratify,
    )


@lru_cache(maxsize=1)
def get_prediction_bundle():
    dataset = load_training_dataset()
    vectorizer = CountVectorizer()
    features = vectorizer.fit_transform(dataset["pid"])
    labels = dataset["Results"]

    final_classifier = VotingClassifier(_build_prediction_estimators())
    final_classifier.fit(features, labels)

    return {
        "vectorizer": vectorizer,
        "classifier": final_classifier,
    }


def predict_pid(pid):
    bundle = get_prediction_bundle()
    vector = bundle["vectorizer"].transform([str(pid)])
    prediction = int(bundle["classifier"].predict(vector)[0])
    return prediction, LABELS[prediction]


def predict_pid_batch(pids):
    bundle = get_prediction_bundle()
    pid_values = [str(pid) for pid in pids]
    vectors = bundle["vectorizer"].transform(pid_values)
    predictions = bundle["classifier"].predict(vectors)
    return [
        {
            "pid": pid,
            "prediction": int(prediction),
            "label": LABELS[int(prediction)],
        }
        for pid, prediction in zip(pid_values, predictions)
    ]


def calculate_model_accuracies():
    dataset = load_training_dataset()
    vectorizer = CountVectorizer()
    features = vectorizer.fit_transform(dataset["pid"])
    labels = dataset["Results"]
    x_train, x_test, y_train, y_test = _split_dataset(features, labels)

    results = []

    estimators = [
        ("Naive Bayes", MultinomialNB()),
        ("SVM", svm.LinearSVC()),
        ("Logistic Regression", LogisticRegression(max_iter=1000, random_state=42, solver="lbfgs")),
        ("Extra Tree Classifier", ExtraTreeClassifier(random_state=42)),
    ]

    for name, estimator in estimators:
        estimator.fit(x_train, y_train)
        predicted = estimator.predict(x_test)
        results.append((name, accuracy_score(y_test, predicted) * 100))

    return results, dataset
