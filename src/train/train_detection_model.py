"""Train the tumor detection model: benign or malignant, from biopsy cell measurements.

Uses the Breast Cancer Wisconsin (Diagnostic) dataset, which comes with scikit-learn:
569 samples from real patients. Only the ten "worst" measurements are used (the average
of the three largest values in each sample), because they score about the same as all 30.

Run with: python -m src.train.train_detection_model
"""

import json

import joblib
import pandas as pd
import sklearn
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, make_scorer, recall_score, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.data import PROJECT_ROOT

MODEL_PATH = PROJECT_ROOT / "models" / "tumor_detection.joblib"
METRICS_PATH = PROJECT_ROOT / "models" / "detection_metrics.json"
LABELS = ["Benign", "Malignant"]
SEED = 42


def load_samples() -> tuple[pd.DataFrame, pd.Series]:
    """Return the ten measurements, named like "concave_points", and the confirmed diagnosis."""
    data = load_breast_cancer(as_frame=True)
    worst = [c for c in data.data.columns if c.startswith("worst ")]
    X = data.data[worst].rename(columns=lambda c: c.removeprefix("worst ").replace(" ", "_"))
    return X, data.target.map({0: "Malignant", 1: "Benign"})


def split():
    X, y = load_samples()
    return train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=y)


def build_model() -> Pipeline:
    return Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=5000, class_weight="balanced")),
    ])


def pick_examples(model, X_test, y_test) -> list[dict]:
    """Choose three test patients the model never saw: a typical one of each kind and the least certain."""
    score = pd.Series(model.predict_proba(X_test)[:, 1], index=X_test.index)
    benign, malignant = score[y_test == "Benign"], score[y_test == "Malignant"]
    rows = [
        (benign - benign.median()).abs().idxmin(),
        (malignant - malignant.median()).abs().idxmin(),
        (score - 0.5).abs().idxmin(),
    ]
    return [{"diagnosis": y_test[i], "values": X_test.loc[i].to_dict()} for i in rows]


def main() -> None:
    X_train, X_test, y_train, y_test = split()
    cv = cross_validate(
        build_model(), X_train, y_train,
        cv=RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=SEED),
        scoring={"accuracy": "accuracy", "roc_auc": "roc_auc",
                 "cancers_caught": make_scorer(recall_score, pos_label="Malignant")})
    model = build_model().fit(X_train, y_train)
    pred = model.predict(X_test)
    metrics = {
        "scikit_learn_version": sklearn.__version__,
        "samples": len(X_train) + len(X_test),
        "test_rows": len(X_test),
        "majority_class_accuracy": float((y_test == "Benign").mean()),
        "cross_validation": {k: float(cv[f"test_{k}"].mean()) for k in ("accuracy", "cancers_caught", "roc_auc")},
        "test": {
            "accuracy": accuracy_score(y_test, pred),
            "cancers_caught": recall_score(y_test, pred, pos_label="Malignant"),
            "roc_auc": roc_auc_score(y_test == "Malignant", model.predict_proba(X_test)[:, 1]),
            "confusion_matrix": confusion_matrix(y_test, pred, labels=LABELS).tolist(),
        },
        "ranges": {c: [float(X_train[c].min()), float(X_train[c].max())] for c in X_train},
        "examples": pick_examples(model, X_test, y_test),
    }
    joblib.dump(model, MODEL_PATH, compress=3)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: metrics[k] for k in ("cross_validation", "test")}, indent=2))


if __name__ == "__main__":
    main()
