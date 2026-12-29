"""Checks that explanations match what the models actually do."""

import math

import pandas as pd
import pytest

from src.predict.explain import input_effects
from src.predict.predict import FEATURES, LABS, load_metrics, load_model, predict

EMPTY = {name: None for name in FEATURES}


def effects(**answers):
    return {f["factor"]: f["effect"] for f in predict({**EMPTY, **answers})["factors"]}


@pytest.mark.parametrize("labs", [{}, {name: 12 for name in LABS}])
def test_effects_add_up_to_the_model_score(labs):
    """All effects together must equal the change in the High-versus-Low log-odds."""
    def gap(result):
        return math.log(result["scores"]["High"] / result["scores"]["Low"])

    name = "with_labs" if labs else "questionnaire"
    model, average = load_model(name), load_metrics()[name]["average_inputs"]

    def total(person):
        frame = pd.DataFrame([{k: float("nan") if v is None else v for k, v in person.items()}])
        return input_effects(model, frame[list(model.feature_names_in_)], average).sum()

    a = {**EMPTY, "Age": 35, "Family_History": "No", **labs}
    b = {**EMPTY, "Age": 70, "Family_History": "Yes", "Smoking_Status": "Current", **labs}
    assert total(b) - total(a) == pytest.approx(gap(predict(b)) - gap(predict(a)), abs=1e-6)


def test_direction_and_order():
    result = effects(Age=70, Family_History="Yes", Smoking_Status="Never")
    assert result["Family_History"] > 0 > result["Smoking_Status"]
    sizes = [abs(v) for v in result.values()]
    assert sizes == sorted(sizes, reverse=True)


def test_only_answered_questions_are_explained():
    assert set(effects(Age=50, BRCA_Mutation="No")) == {"Age_And_Menopause", "BRCA_Mutation"}
