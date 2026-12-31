"""Predict a synthetic breast cancer risk level for one person.

Uses the lab model only when all five lab values are given. Otherwise it uses the
questionnaire model, so missing lab values are never guessed. Nothing is stored.
"""

import json
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd
import yaml

from src.data import PROJECT_ROOT, load_feature_lists
from src.predict.explain import explain, model_inputs

MODEL_DIR = PROJECT_ROOT / "models"
_schema = yaml.safe_load((PROJECT_ROOT / "config" / "feature_schema.yaml").read_text(encoding="utf-8"))
FEATURES = _schema["features"]
LAB_FEATURES = _schema["lab_features"]
QUESTIONNAIRE, LABS = load_feature_lists()

# Skipping any of these noticeably lowers the share of high-risk people the model catches.
# With up to two skipped it still catches about 70%; see reports/model_design.md.
KEY_QUESTIONS = [
    "Family_History", "BRCA_Mutation", "Breast_Density", "Previous_Radiation_Exposure", "Menopausal_Status",
    "Hormone_Replacement_Therapy", "Smoking_Status", "Alcohol_Intake", "Physical_Activity",
]
MAX_SKIPPED_KEY_QUESTIONS = 2


@lru_cache(maxsize=None)
def load_model(name: str):
    path = MODEL_DIR / f"risk_{name}.joblib"
    if not path.exists():
        raise FileNotFoundError(f"Model not found at {path}. Run: python -m src.train.train_pre_model")
    return joblib.load(path)


@lru_cache(maxsize=None)
def load_metrics() -> dict:
    return json.loads((MODEL_DIR / "metrics.json").read_text(encoding="utf-8"))


def _clean(name: str, meta: dict, raw):
    """Return a float, a string, or NaN when the value is missing."""
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return np.nan
    if meta["type"] != "numeric":
        return str(raw)
    try:
        return float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Feature '{name}' expects a numeric value, got {raw!r}") from exc


def predict(input_dict: dict) -> dict:
    """Return the predicted level, class scores, which model was used and why.

    Every questionnaire feature must be a key; its value may be None. Lab features are
    optional. ``skipped_key`` lists unanswered key questions, and ``reliable`` is False when
    there are too many of them to trust the prediction. ``ignored_labs`` lists lab values that were given but not used, and
    ``factors`` lists how each answer moved the result (see ``explain``).
    """
    for name in FEATURES:
        if name not in input_dict:
            raise ValueError(f"Missing required feature: {name}")
    row = {n: _clean(n, m, input_dict[n]) for n, m in FEATURES.items()}
    labs = {n: _clean(n, m, input_dict.get(n)) for n, m in LAB_FEATURES.items()}
    given = [n for n, v in labs.items() if not pd.isna(v)]

    use_labs = len(given) == len(LABS)
    name = "with_labs" if use_labs else "questionnaire"
    columns = QUESTIONNAIRE + (LABS if use_labs else [])
    model = load_model(name)
    frame = pd.DataFrame([{**row, **labs}])[columns]
    average = load_metrics()[name]["average_inputs"]
    probabilities = model.named_steps["clf"].predict_proba([model_inputs(model, frame, average)])[0]
    scores = dict(zip(model.classes_, map(float, probabilities)))
    skipped_key = [n for n in KEY_QUESTIONS if pd.isna(row[n])]
    return {
        "prediction": str(max(scores, key=scores.get)),
        "scores": scores,
        "model": name,
        "skipped_key": skipped_key,
        "reliable": len(skipped_key) <= MAX_SKIPPED_KEY_QUESTIONS,
        "ignored_labs": [] if use_labs else given,
        "factors": explain(model, frame, average),
    }
