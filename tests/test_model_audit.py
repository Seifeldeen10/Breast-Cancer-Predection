"""Checks on the saved models and their reported metrics."""

import pytest
from sklearn.metrics import accuracy_score, recall_score
from sklearn.model_selection import train_test_split

from src.data import TARGET, load_feature_lists, risk_label
from src.predict.predict import load_metrics, load_model
from src.webapp.form_config import BINARY_CONFIG, LAB_CONFIG, MULTI_CAT_CONFIG, NUMERIC_CONFIG

QUESTIONNAIRE, LABS = load_feature_lists()
EXPECTED = {"questionnaire": QUESTIONNAIRE, "with_labs": QUESTIONNAIRE + LABS}


@pytest.mark.parametrize("name", EXPECTED)
def test_model_uses_only_approved_features(name):
    assert list(load_model(name).feature_names_in_) == EXPECTED[name]
    assert load_metrics()[name]["features"] == EXPECTED[name]


def test_form_asks_for_every_model_input():
    """Regression test: the old model relied on inputs that the form never asked for."""
    assert {*NUMERIC_CONFIG, *BINARY_CONFIG, *MULTI_CAT_CONFIG} == set(QUESTIONNAIRE)
    assert set(LAB_CONFIG) == set(LABS)


@pytest.mark.parametrize("name", EXPECTED)
def test_reported_metrics_match_saved_model(name, dataset_df):
    y = dataset_df[TARGET]
    _, X_test, _, y_test = train_test_split(dataset_df, y, test_size=0.2, random_state=42, stratify=y)
    y_test = risk_label(y_test)
    pred = load_model(name).predict(X_test[EXPECTED[name]])
    reported = load_metrics()[name]["test"]
    assert accuracy_score(y_test, pred) == pytest.approx(reported["accuracy"], abs=1e-6)
    high = recall_score(y_test, pred, labels=["High"], average=None)[0]
    assert high == pytest.approx(reported["recall"]["High"], abs=1e-6)


def test_none_is_a_category_not_missing(dataset_df):
    """ "None" alcohol intake means a non-drinker and must not be read as missing."""
    assert dataset_df["Alcohol_Intake"].isna().sum() == 0
    assert "None" in set(dataset_df["Alcohol_Intake"])
