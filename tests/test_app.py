"""Runs the real Streamlit app without a browser, in both languages."""

import pytest
from streamlit.testing.v1 import AppTest

from src.data import PROJECT_ROOT
from src.webapp.form_config import LAB_CONFIG
from src.webapp.i18n import TEXT


@pytest.fixture
def app():
    return AppTest.from_file(str(PROJECT_ROOT / "src" / "webapp" / "app.py"), default_timeout=30).run()


def field(app, name):
    return next(w for w in [*app.number_input, *app.radio, *app.selectbox] if w.key.startswith(f"field:{name}:"))


def shown(app):
    return {w.key.split(":")[1] for w in [*app.number_input, *app.radio, *app.selectbox] if w.key.startswith("field:")}


def press(app, key):
    app.button(key=key).click().run()
    assert not app.exception


def start(app, gender="Female"):
    field(app, "Age").set_value(52)
    field(app, "Gender").set_value(gender)


def go_to_result(app):
    while app.session_state.step < 5:
        press(app, "next")


def page_text(app):
    parts = [*app.markdown, *app.warning, *app.error, *app.info, *app.caption, *app.subheader, *app.title]
    return " ".join([*(e.value for e in parts), *(h.proto.body for h in app.get("html"))])


def test_required_fields_block_next_step(app):
    press(app, "next")
    assert app.session_state.step == 0
    assert "Please fill in: Age (years), Gender" in page_text(app)


def test_every_question_can_be_reached(app):
    """All model inputs are asked somewhere, except BMI, which is calculated."""
    from src.data import load_feature_lists
    seen = shown(app)
    start(app)
    for _ in range(4):
        press(app, "next")
        if "Parity" in shown(app):
            field(app, "Parity").set_value(2).run()
        seen |= shown(app)
    questionnaire, labs = load_feature_lists()
    assert seen == {*questionnaire, *labs} - {"BMI"}


def test_result_explains_answers(app):
    start(app)
    press(app, "next")
    press(app, "next")
    field(app, "Family_History").set_value("Yes")
    go_to_result(app)
    text = page_text(app)
    assert "Family history of breast cancer" in text
    assert "Raised risk strongly" in text
    assert "Questions left empty: 21" in text


def test_answers_survive_going_back_and_changing_language(app):
    start(app)
    press(app, "next")
    field(app, "Menopausal_Status").set_value("Pre")
    press(app, "back")
    assert field(app, "Age").value == 52
    app.get("button_group")[0].set_value("ar").run()
    assert not app.exception
    assert field(app, "Age").value == 52
    assert field(app, "Gender").value == "Female"
    press(app, "next")
    assert field(app, "Menopausal_Status").value == "Pre"


def test_same_prediction_in_both_languages(app):
    start(app)
    go_to_result(app)
    bars = [h.proto.body for h in app.get("html") if "bc-score" in h.proto.body and "<style>" not in h.proto.body][0]
    app.get("button_group")[0].set_value("ar").run()
    assert not app.exception
    arabic = [h.proto.body for h in app.get("html") if "bc-score" in h.proto.body and "<style>" not in h.proto.body][0]
    assert TEXT["ar"]["predicted"] in page_text(app)
    for en, ar in TEXT["en"]["levels"].items():
        bars = bars.replace(ar, TEXT["ar"]["levels"][en])
    assert bars == arabic


def test_no_births_hides_pregnancy_questions(app):
    start(app)
    press(app, "next")
    field(app, "Parity").set_value(0).run()
    assert not shown(app) & {"Age_First_Pregnancy", "Breastfeeding_History"}


def test_men_skip_reproductive_questions(app):
    start(app, "Male")
    press(app, "next")
    assert not shown(app)
    go_to_result(app)
    text = page_text(app)
    assert "very few men" in text
    assert "Pregnancy" not in text


@pytest.mark.parametrize("complete", [True, False])
def test_lab_values(app, complete):
    start(app)
    for _ in range(4):
        press(app, "next")
    names = list(LAB_CONFIG) if complete else ["CEA_Level"]
    for name in names:
        field(app, name).set_value(10.0)
    press(app, "next")
    text = page_text(app)
    assert ("Genomic risk score" in text or "CA 15-3" in text) == complete
    assert ("were not used" in text) != complete


def test_restart_clears_answers(app):
    start(app)
    go_to_result(app)
    press(app, "restart")
    assert app.session_state.step == 0
    assert field(app, "Age").value is None
