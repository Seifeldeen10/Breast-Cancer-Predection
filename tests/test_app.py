"""Runs the real Streamlit app without a browser."""

import pytest
from streamlit.testing.v1 import AppTest

from src.data import PROJECT_ROOT
from src.webapp.form_config import LAB_CONFIG


@pytest.fixture
def app():
    return AppTest.from_file(str(PROJECT_ROOT / "src" / "webapp" / "app.py"), default_timeout=30).run()


def number(app, label):
    return next(w for w in app.number_input if w.label.startswith(label))


def fill_required(app):
    number(app, "Age (").set_value(52)
    next(w for w in app.radio if w.label.startswith("Gender")).set_value("Female")


def page_text(app):
    return " ".join(e.value for e in [*app.markdown, *app.warning, *app.error])


def test_required_fields_block_prediction(app):
    app.button[0].click().run()
    assert not app.exception
    assert "Please fill in: Age, Gender" in page_text(app)
    assert not app.metric


def test_questionnaire_only(app):
    fill_required(app)
    app.button[0].click().run()
    assert not app.exception
    assert "Questionnaire model" in page_text(app)
    assert len(app.metric) == 3
    assert "22 question(s) were left blank" in page_text(app)


def test_all_labs_use_lab_model(app):
    fill_required(app)
    for cfg in LAB_CONFIG.values():
        number(app, cfg["label"]).set_value(10.0)
    app.button[0].click().run()
    assert not app.exception
    assert "Lab model" in page_text(app)


def test_partial_labs_warn(app):
    fill_required(app)
    number(app, "CEA").set_value(4.0)
    app.button[0].click().run()
    assert "Questionnaire model" in page_text(app)
    assert "were not used" in page_text(app)
