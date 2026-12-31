"""Dataset loading and feature lists shared by training, prediction and tests."""

from pathlib import Path

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "BCRSD_30K.csv"
FEATURES_PATH = PROJECT_ROOT / "config" / "pre_risk_features.yaml"
TARGET = "Breast_Cancer_Risk"
# The models answer one question: is this profile high risk or not?
LABELS = ["Not high", "High"]

# pandas treats the text "None" as missing by default. In this dataset "None" is a
# real answer (for example, a non-drinker), so only these markers count as missing.
NA_VALUES = ["", "NA", "N/A", "NaN", "nan", "null", "NULL"]


def read_csv(path, **kwargs) -> pd.DataFrame:
    """Read a delimited file while keeping "None" as a real category."""
    return pd.read_csv(path, keep_default_na=False, na_values=NA_VALUES, **kwargs)


def load_dataset() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at {DATA_PATH}. See the README for the download link.")
    return read_csv(DATA_PATH)


def risk_label(levels: pd.Series) -> pd.Series:
    """Merge the dataset's Low and Moderate levels into "Not high"."""
    return levels.map({"Low": "Not high", "Moderate": "Not high", "High": "High"})


def load_feature_lists() -> tuple[list[str], list[str]]:
    """Return (questionnaire features, lab features)."""
    cfg = yaml.safe_load(FEATURES_PATH.read_text(encoding="utf-8"))
    return cfg["questionnaire_features"], cfg["lab_features"]
