"""Checks the tumor detection model, its reported results and its explanations."""

import math

import pytest

from src.predict.detect import GROUPS, MEASUREMENTS, detect, load_detection_metrics, load_detector
from src.train.train_detection_model import split
from src.webapp.detection_text import DETECTION_TEXT, SECTIONS


def test_reported_results_match_the_saved_model():
    _, X_test, _, y_test = split()
    correct = (load_detector().predict(X_test) == y_test).mean()
    assert correct == pytest.approx(load_detection_metrics()["test"]["accuracy"])


def test_examples_were_not_used_for_training():
    X_train, X_test, _, y_test = split()
    for example in load_detection_metrics()["examples"]:
        values = [example["values"][c] for c in X_test]
        assert not (X_train == values).all(axis=1).any()
        match = (X_test == values).all(axis=1)
        assert y_test[match].tolist() == [example["diagnosis"]]


def test_effects_add_up_to_the_model_score():
    constant = load_detector().named_steps["clf"].intercept_[0]
    for example in load_detection_metrics()["examples"]:
        result = detect(example["values"])
        log_odds = math.log(result["scores"]["Malignant"] / result["scores"]["Benign"])
        assert sum(f["effect"] for f in result["factors"]) + constant == pytest.approx(log_odds)


def test_missing_measurement_is_rejected():
    values = load_detection_metrics()["examples"][0]["values"]
    with pytest.raises(ValueError, match="texture"):
        detect({**values, "texture": None})


def test_text_is_complete_in_both_languages():
    en, ar = DETECTION_TEXT["en"], DETECTION_TEXT["ar"]
    assert en.keys() == ar.keys()
    for key, value in en.items():
        if isinstance(value, dict):
            assert value.keys() == ar[key].keys()
    assert set(en["measurements"]) == set(MEASUREMENTS) == set(load_detector().feature_names_in_)
    assert en["groups"].keys() == en["group_notes"].keys() == GROUPS.keys()
    assert SECTIONS["en"].keys() == SECTIONS["ar"].keys()
