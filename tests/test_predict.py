import pytest

from src.predict.predict import LAB_FEATURES


def load_schema():
    from pathlib import Path
    project_root = Path(__file__).resolve().parents[1]
    schema_path = project_root / "config" / "feature_schema.yaml"
    import yaml
    with open(schema_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)["features"]

def test_predict_valid_input():
    """A valid minimal input should produce a prediction dict with scores."""
    schema = load_schema()
    # Build a minimal valid input using the first value of each feature; numeric -> 0, categorical -> placeholder
    input_data = {}
    for name, meta in schema.items():
        if meta["type"] == "numeric":
            input_data[name] = 0
        else:
            input_data[name] = "PLACEHOLDER"
    from src.predict.predict import predict
    result = predict(input_data)
    assert isinstance(result, dict)
    assert "prediction" in result and "scores" in result
    assert isinstance(result["scores"], dict)
    assert set(result["scores"]) == {"Not high", "High"}
    assert result["model"] == "questionnaire"

def test_predict_missing_required_feature():
    """Missing a required feature should raise ValueError."""
    from src.predict.predict import predict
    schema = load_schema()
    required_feature = next(iter(schema))
    input_data = {k: (0 if v["type"] == "numeric" else "PLACEHOLDER") for k, v in schema.items() if k != required_feature}
    with pytest.raises(ValueError) as exc:
        predict(input_data)
    assert required_feature in str(exc.value)

def test_predict_invalid_numeric_value():
    """Providing a non‑numeric string for a numeric column should raise ValueError."""
    from src.predict.predict import predict
    schema = load_schema()
    numeric_feature = None
    for name, meta in schema.items():
        if meta["type"] == "numeric":
            numeric_feature = name
            break
    assert numeric_feature is not None
    input_data = {}
    for name, meta in schema.items():
        if meta["type"] == "numeric":
            input_data[name] = "not_a_number"
        else:
            input_data[name] = "PLACEHOLDER"
    with pytest.raises(ValueError) as exc:
        predict(input_data)
    assert numeric_feature in str(exc.value)

def test_predict_unseen_categorical_allowed():
    """An unseen categorical value should be accepted (handled by OneHotEncoder)."""
    from src.predict.predict import predict
    schema = load_schema()
    input_data = {}
    for name, meta in schema.items():
        if meta["type"] == "numeric":
            input_data[name] = 0
        else:
            input_data[name] = "UNSEEN_CATEGORY_VALUE"
    result = predict(input_data)
    assert "prediction" in result and "scores" in result


def test_model_choice_depends_on_complete_labs():
    """The lab model is used only when all lab values are present."""
    from src.predict.predict import predict
    base = {k: None for k in load_schema()}
    labs = {k: 10 for k in LAB_FEATURES}
    assert predict({**base, **labs})["model"] == "with_labs"

    partial = {**labs, "CEA_Level": None}
    result = predict({**base, **partial})
    assert result["model"] == "questionnaire"
    assert set(result["ignored_labs"]) == set(LAB_FEATURES) - {"CEA_Level"}
    assert result["scores"] == predict(base)["scores"]


def test_higher_risk_profile_scores_higher():
    from src.predict.predict import predict
    base = {k: None for k in load_schema()}
    low = predict({**base, "Age": 30, "Family_History": "No", "BRCA_Mutation": "No"})
    high = predict({**base, "Age": 75, "Family_History": "Yes", "BRCA_Mutation": "Yes"})
    assert high["scores"]["High"] > low["scores"]["High"]


def test_skipping_a_question_is_not_the_same_as_answering_no():
    """Regression test: a skipped answer used to count as the most common one, usually "No"."""
    from src.predict.predict import KEY_QUESTIONS, predict
    base = {k: None for k in load_schema()}
    for name in ("Family_History", "BRCA_Mutation"):
        no, skipped, yes = (predict({**base, name: v})["scores"]["High"] for v in ("No", None, "Yes"))
        assert no < skipped < yes
    result = predict(base)
    assert result["skipped_key"] == KEY_QUESTIONS and not result["reliable"]


def test_complete_answers_match_the_plain_model(dataset_df):
    """Filling skipped answers must not change anything when no answer was skipped."""
    from src.predict.predict import QUESTIONNAIRE, load_model, predict
    rows = dataset_df[QUESTIONNAIRE].dropna().head(20)
    expected = load_model("questionnaire").predict(rows)
    assert [predict(r)["prediction"] for r in rows.to_dict("records")] == list(expected)
