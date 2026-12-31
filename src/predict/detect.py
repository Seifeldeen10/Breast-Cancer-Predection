"""Classify a tumor as benign or malignant from ten biopsy cell measurements."""

import json
from functools import lru_cache

import joblib
import pandas as pd

from src.data import PROJECT_ROOT

MODEL_DIR = PROJECT_ROOT / "models"
# Measurements that describe the same thing are explained together.
GROUPS = {
    "size": ["radius", "perimeter", "area"],
    "outline": ["compactness", "concavity", "concave_points", "fractal_dimension"],
    "texture": ["texture"],
    "smoothness": ["smoothness"],
    "symmetry": ["symmetry"],
}
MEASUREMENTS = [name for names in GROUPS.values() for name in names]


@lru_cache(maxsize=None)
def load_detector():
    return joblib.load(MODEL_DIR / "tumor_detection.joblib")


@lru_cache(maxsize=None)
def load_detection_metrics() -> dict:
    return json.loads((MODEL_DIR / "detection_metrics.json").read_text(encoding="utf-8"))


def detect(values: dict) -> dict:
    """Return the predicted class, both scores, and how far each group moved the result.

    Positive effects point to malignant. They are measured from the average sample, and
    together with the model's constant they add up exactly to its log-odds.
    """
    missing = [m for m in MEASUREMENTS if values.get(m) is None]
    if missing:
        raise ValueError(f"Missing measurements: {', '.join(missing)}")
    model = load_detector()
    frame = pd.DataFrame([{m: float(values[m]) for m in model.feature_names_in_}])
    scaled = model.named_steps["scaler"].transform(frame)[0]
    effect = dict(zip(model.feature_names_in_, scaled * model.named_steps["clf"].coef_[0]))
    factors = [{"factor": g, "effect": float(sum(effect[m] for m in names))} for g, names in GROUPS.items()]
    return {
        "prediction": str(model.predict(frame)[0]),
        "scores": dict(zip(model.classes_, map(float, model.predict_proba(frame)[0]))),
        "factors": sorted(factors, key=lambda f: -abs(f["effect"])),
    }
