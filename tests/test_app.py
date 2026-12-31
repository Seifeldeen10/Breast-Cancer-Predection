"""Runs the real Streamlit app without a browser, in both languages."""

import re

import pytest
from streamlit.testing.v1 import AppTest

from src.data import PROJECT_ROOT
from src.predict.detect import load_detection_metrics
from src.webapp.detection_text import DETECTION_TEXT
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


# The key questions, answered without risk factors.
KEY_ANSWERS = {
    "Menopausal_Status": "Pre", "Hormone_Replacement_Therapy": "No", "Family_History": "No", "BRCA_Mutation": "No",
    "Previous_Radiation_Exposure": "No", "Breast_Density": "B", "Smoking_Status": "Never", "Alcohol_Intake": "None",
    "Physical_Activity": "Moderate",
}


def go_to_result(app, **changes):
    """Answer the key questions on the way. A change to None skips that question."""
    for name, value in changes.items():
        assert name in KEY_ANSWERS, name
    while app.session_state.step < 5:
        for name in shown(app) & KEY_ANSWERS.keys():
            field(app, name).set_value({**KEY_ANSWERS, **changes}[name])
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
    go_to_result(app, Family_History="Yes")
    text = page_text(app)
    assert "Family history of breast cancer" in text
    assert "Raised risk strongly" in text
    assert "less reliable because you skipped" not in text


def test_both_answers_are_shown(app):
    start(app)
    go_to_result(app)
    assert TEXT["en"]["not_high_note"] in page_text(app)
    press(app, "edit")
    go_to_result(app, Family_History="Yes", BRCA_Mutation="Yes")
    text = page_text(app)
    assert '<div class="bc-card High">' in text
    assert TEXT["en"]["not_high_note"] not in text

def test_two_skipped_key_questions_still_give_a_result(app):
    start(app)
    go_to_result(app, BRCA_Mutation=None, Breast_Density=None)
    text = page_text(app)
    assert '<div class="bc-card Not high">' in text
    assert "you skipped: BRCA gene mutation, Breast density on a mammogram" in text


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_too_many_skipped_key_questions_give_no_level(app, lang):
    start(app)
    go_to_result(app, BRCA_Mutation=None, Breast_Density=None, Family_History=None)
    app.get("button_group")[0].set_value(lang).run()
    text = page_text(app)
    assert TEXT[lang]["not_enough"] in text
    assert TEXT[lang]["answer_more"].format(n=1) in text
    assert TEXT[lang]["predicted"] not in text
    press(app, "edit")
    assert "Family_History" in shown(app)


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
    def result():
        """The level's style and the bar lengths, which do not depend on the language."""
        html = "".join(h.proto.body for h in app.get("html") if "<style>" not in h.proto.body)
        return re.findall(r'bc-card ([^"]+)"|<b style="width:(\d+%)"', html)

    start(app)
    go_to_result(app, Family_History="Yes")
    english = result()
    assert len(english) > 3
    app.get("button_group")[0].set_value("ar").run()
    assert not app.exception
    assert TEXT["ar"]["predicted"] in page_text(app)
    assert result() == english


def test_risk_result_shows_no_percentage(app):
    """A model score could be mistaken for a real chance of cancer."""
    start(app)
    go_to_result(app, Family_History="Yes", BRCA_Mutation="Yes")
    visible = re.sub(r"<style>.*?</style>|<[^>]+>", " ", page_text(app), flags=re.S)
    assert "%" not in visible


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
    while app.session_state.step < 4:
        for name in shown(app) & KEY_ANSWERS.keys():
            field(app, name).set_value(KEY_ANSWERS[name])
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


# --- Tumor check section ------------------------------------------------------------
def open_tumor_check(app):
    app.get("button_group")[1].set_value("detection").run()
    assert not app.exception


def test_tumor_check_shows_each_example(app):
    open_tumor_check(app)
    for number, example in enumerate(load_detection_metrics()["examples"]):
        press(app, f"example{number}")
        assert f"Confirmed diagnosis for this patient: **{example['diagnosis']}**" in page_text(app)
        # The only percentage shown is how many cancers the model missed in testing.
        visible = re.sub(r"<style>.*?</style>|<[^>]+>", " ", page_text(app), flags=re.S)
        assert re.findall(r"\d+%", visible) == ["4%"]


def test_tumor_check_measurements_can_be_changed(app):
    open_tumor_check(app)
    texture = next(w for w in app.number_input if w.key.startswith("cell:texture:"))
    texture.set_value(45.0).run()
    assert not app.exception
    assert "You changed this patient's measurements" in page_text(app)
    app.get("button_group")[0].set_value("ar").run()
    assert not app.exception
    assert next(w for w in app.number_input if w.key.startswith("cell:texture:")).value == 45.0
    assert DETECTION_TEXT["ar"]["changed"] in page_text(app)
    next(w for w in app.number_input if w.key.startswith("cell:texture:")).set_value(None).run()
    assert not app.exception
    assert DETECTION_TEXT["ar"]["incomplete"] in page_text(app)


def test_questionnaire_answers_survive_visiting_the_tumor_check(app):
    start(app)
    press(app, "next")
    open_tumor_check(app)
    app.get("button_group")[1].set_value("risk").run()
    assert app.session_state.step == 1
    press(app, "back")
    assert field(app, "Age").value == 52
