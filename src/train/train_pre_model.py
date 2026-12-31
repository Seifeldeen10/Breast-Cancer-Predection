"""Train the two risk models used by the web app.

* questionnaire: only what the form always asks for.
* with_labs: the same inputs plus five lab values.

Both predict whether a profile is high risk or not.

Models are compared with cross-validation on the training split. The test split is
used once, to report the chosen model. Run with: python -m src.train.train_pre_model
"""

import json

import joblib
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import LABELS, PROJECT_ROOT, TARGET, load_dataset, load_feature_lists, risk_label

MODEL_DIR = PROJECT_ROOT / "models"
SEED = 42
# Prefer the simplest model whose macro-F1 is within this margin of the best one.
TOLERANCE = 0.01


def build_pipeline(X: pd.DataFrame, clf) -> Pipeline:
    numeric = X.select_dtypes(include="number").columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    preprocess = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), numeric),
        ("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), categorical),
    ])
    return Pipeline([("preprocess", preprocess), ("clf", clf)])


def candidates() -> dict:
    """Candidate classifiers, simplest first. Balanced weights help catch high-risk cases."""
    return {
        "logistic_regression": LogisticRegression(max_iter=2000, class_weight="balanced"),
        "random_forest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=SEED, n_jobs=-1),
        "gradient_boosting": HistGradientBoostingClassifier(
            learning_rate=0.05, max_iter=200, l2_regularization=1.0, class_weight="balanced", random_state=SEED),
    }


def evaluate(pipe: Pipeline, X, y) -> dict:
    pred = pipe.predict(X)
    recalls = recall_score(y, pred, labels=LABELS, average=None)
    return {
        "accuracy": accuracy_score(y, pred),
        "balanced_accuracy": balanced_accuracy_score(y, pred),
        "macro_f1": f1_score(y, pred, average="macro"),
        "roc_auc": roc_auc_score(y == "High", pipe.predict_proba(X)[:, list(pipe.classes_).index("High")]),
        "precision_high": precision_score(y, pred, pos_label="High"),
        "recall": dict(zip(LABELS, recalls.tolist())),
        "confusion_matrix": confusion_matrix(y, pred, labels=LABELS).tolist(),
    }


def train_variant(name: str, X_train, X_test, y_train, y_test) -> dict:
    cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
    scores = {}
    for model, clf in candidates().items():
        res = cross_validate(build_pipeline(X_train, clf), X_train, y_train, cv=cv, scoring=["accuracy", "f1_macro"])
        scores[model] = {
            "accuracy": res["test_accuracy"].mean(),
            "macro_f1": res["test_f1_macro"].mean(),
            "macro_f1_std": res["test_f1_macro"].std(),
        }
    best = max(s["macro_f1"] for s in scores.values())
    chosen = next(m for m, s in scores.items() if s["macro_f1"] >= best - TOLERANCE)
    pipe = build_pipeline(X_train, candidates()[chosen]).fit(X_train, y_train)
    joblib.dump(pipe, MODEL_DIR / f"risk_{name}.joblib", compress=3)
    return {
        "selected_model": chosen,
        "features": X_train.columns.tolist(),
        # Average model inputs, used as the comparison point when explaining a prediction.
        "average_inputs": pipe.named_steps["preprocess"].transform(X_train).mean(axis=0).tolist(),
        "cross_validation": scores,
        "test": evaluate(pipe, X_test, y_test),
    }


def main() -> None:
    MODEL_DIR.mkdir(exist_ok=True)
    questionnaire, labs = load_feature_lists()
    df = load_dataset()
    y = df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        df[questionnaire + labs], y, test_size=0.2, random_state=SEED, stratify=y)
    y_train, y_test = risk_label(y_train), risk_label(y_test)
    metrics = {
        "scikit_learn_version": sklearn.__version__,
        "labels": LABELS,
        "test_rows": len(y_test),
        "majority_class_accuracy": float((y_test == y_train.mode()[0]).mean()),
    }
    for name, cols in {"questionnaire": questionnaire, "with_labs": questionnaire + labs}.items():
        metrics[name] = train_variant(name, X_train[cols], X_test[cols], y_train, y_test)
        test = metrics[name]["test"]
        print(f"{name}: {metrics[name]['selected_model']}, accuracy {test['accuracy']:.3f}, "
              f"macro-F1 {test['macro_f1']:.3f}, high-risk recall {test['recall']['High']:.3f}")
    (MODEL_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
