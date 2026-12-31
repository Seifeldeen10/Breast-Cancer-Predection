"""Streamlit app with two sections: a risk questionnaire and a tumor check.

Available in English and Arabic. Answers stay in the browser session and are not saved.
Run with: streamlit run src/webapp/app.py
"""

import sys
from pathlib import Path

import streamlit as st

# Streamlit runs this file directly, so make the repository root importable.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import load_feature_lists  # noqa: E402
from src.predict.predict import predict  # noqa: E402
from src.webapp.detection import detection_section  # noqa: E402
from src.webapp.detection_text import DETECTION_TEXT, SECTIONS  # noqa: E402
from src.webapp.form_config import (  # noqa: E402
    BINARY_CONFIG, LAB_CONFIG, MULTI_CAT_CONFIG, NUMERIC_CONFIG, REQUIRED_FIELDS,
    apply_skipped_answers, calculate_bmi, format_form_payload,
)
from src.webapp.i18n import LANGUAGES, TEXT, field_help, field_label, option_label  # noqa: E402
from src.webapp.results import CSS, RTL_CSS, factor_chart, result_card, score_bars, stepper  # noqa: E402

STEP_FIELDS = [
    ["Age", "Gender", "Height_cm", "Weight_kg"],
    ["Menopausal_Status", "Age_First_Menstruation", "Hormone_Replacement_Therapy", "Oral_Contraceptive_Use",
     "Parity", "Age_First_Pregnancy", "Breastfeeding_History"],
    ["Family_History", "BRCA_Mutation", "Previous_Benign_Breast_Disease", "Previous_Radiation_Exposure",
     "Diabetes", "Hypertension", "Breast_Density"],
    ["Smoking_Status", "Alcohol_Intake", "Physical_Activity", "Diet_Quality", "Stress_Level", "Sleep_Hours"],
    list(LAB_CONFIG),
]
RESULT_STEP = len(STEP_FIELDS)
QUESTIONNAIRE, _ = load_feature_lists()

st.set_page_config(page_title="Breast Cancer ML Prototype", page_icon="🧬", layout="centered")
state = st.session_state
state.setdefault("step", 0)
state.setdefault("answers", {})
state.setdefault("section", "risk")
answers = state.answers


# --- State ------------------------------------------------------------------------
# Streamlit forgets a widget's value once it leaves the page, so every answer is copied
# into ``answers``. Widget keys look like "field:Age:en".
def save_answers() -> None:
    for key in list(state):
        if isinstance(key, str) and key.startswith("field:"):
            answers[key.split(":")[1]] = state[key]


def go_to(step: int) -> None:
    save_answers()
    missing = [f for f in REQUIRED_FIELDS if answers.get(f) is None]
    state.missing = missing if step > 0 else []
    state.step = 0 if missing else step


def restart() -> None:
    answers.clear()
    state.step, state.missing = 0, []


save_answers()
lang = st.segmented_control(
    "Language / اللغة", list(LANGUAGES), format_func=LANGUAGES.get, default="en", key="lang",
    label_visibility="collapsed",
) or "en"
t = TEXT[lang]
st.html(CSS + (RTL_CSS if lang == "ar" else ""))
section_key = f"section:{lang}"
if section_key not in state:
    state[section_key] = state.section
state.section = st.segmented_control(
    "Section", list(SECTIONS[lang])[::-1 if lang == "ar" else 1], format_func=SECTIONS[lang].get, key=section_key,
    label_visibility="collapsed", width="stretch",
) or state.section


# --- Questions --------------------------------------------------------------------
def ask(name: str) -> None:
    key = f"field:{name}:{lang}"
    if key not in state:
        state[key] = answers.get(name)
    label = field_label(name, lang) + (" *" if name in REQUIRED_FIELDS else "")
    common = {"label": label, "help": field_help(name, lang), "key": key}

    if name in NUMERIC_CONFIG or name in LAB_CONFIG:
        cfg = {**NUMERIC_CONFIG, **LAB_CONFIG}[name]
        answers[name] = st.number_input(
            min_value=cfg["min_value"], max_value=cfg["max_value"], step=cfg["step"], value=None, **common)
        return
    options = {**BINARY_CONFIG, **MULTI_CAT_CONFIG}[name]["options"]
    if name == "Breastfeeding_History":
        options = [o for o in options if o != "Not Applicable"]  # set automatically when there are no births
        if state[key] not in options:
            state[key] = None

    def show(value):
        return option_label(name, value, lang)

    if name in BINARY_CONFIG:
        answers[name] = st.radio(options=options, index=None, horizontal=True, format_func=show, **common)
    else:
        answers[name] = st.selectbox(
            options=options, index=None, placeholder=t["choose"], format_func=show, **common)


def question_step(step: int) -> None:
    fields = STEP_FIELDS[step]
    st.subheader(t["steps"][step], anchor=False)
    if step == 1 and answers.get("Gender") == "Male":
        st.info(t["male_reproductive"])
        fields = []
    else:
        st.caption(t["step_help"][step])

    shown = 0
    for name in fields:
        # Only ask about pregnancy and breastfeeding after at least one birth.
        if name in ("Age_First_Pregnancy", "Breastfeeding_History") and not answers.get("Parity"):
            continue
        if shown % 2 == 0:
            columns = st.columns(2)  # one row at a time keeps the order right on phones
        with columns[shown % 2]:
            ask(name)
        shown += 1
    if step == 0:
        bmi = calculate_bmi(answers.get("Height_cm"), answers.get("Weight_kg"))
        if bmi is not None:
            st.caption(t["bmi"].format(bmi=f"{bmi:.1f}"))
        if state.get("missing"):
            names = "، " if lang == "ar" else ", "
            st.error(t["missing"].format(fields=names.join(field_label(f, lang) for f in state.missing)))


def navigation(step: int) -> None:
    back, forward = st.columns(2)
    if step > 0:
        back.button(t["back"], on_click=go_to, args=(step - 1,), width="stretch", key="back")
    last = step == RESULT_STEP - 1
    forward.button(t["see_result"] if last else t["next"], on_click=go_to, args=(step + 1,),
                   type="primary", width="stretch", key="next")


# --- Result -----------------------------------------------------------------------
def factor_text(factor: str, payload: dict) -> tuple[str, str]:
    """Return a factor's name and the answer it is based on."""
    if factor == "Age_And_Menopause":
        parts = [t["years"].format(n=payload["Age"])]
        if payload.get("Menopausal_Status") and payload["Gender"] == "Female":
            parts.append(option_label("Menopausal_Status", payload["Menopausal_Status"], lang))
        return t["groups"][factor], " · ".join(parts)
    if factor == "Body_Size":
        return t["groups"][factor], f"BMI {payload['BMI']:.1f}" if payload.get("BMI") else ""
    if factor == "Pregnancy_History":
        births = payload.get("Parity")
        return t["groups"][factor], "" if births is None else f"{field_label('Parity', lang)}: {births}"
    return field_label(factor, lang), option_label(factor, str(payload[factor]), lang)


def result_step() -> None:
    payload = format_form_payload({
        **{f: None for f in QUESTIONNAIRE}, **apply_skipped_answers(answers)})
    male = payload["Gender"] == "Male"
    result = predict(payload)
    level = result["prediction"]

    st.html(result_card(t["predicted"], level, t["levels"]))
    if level != "High":
        st.caption(t["not_high_note"])
    if male:
        st.warning(t["male_warning"])

    st.subheader(t["why"], anchor=False)
    st.caption(t["why_note"])
    # Men are not asked the reproductive questions, so those are not shown as reasons.
    hidden = {"Pregnancy_History", "Hormone_Replacement_Therapy", "Oral_Contraceptive_Use"} if male else set()
    factors = [
        (*factor_text(f["factor"], payload), f["effect"])
        for f in result["factors"] if f["factor"] not in hidden and abs(f["effect"]) >= 0.1
    ][:7]
    if factors:
        st.html(factor_chart(factors, t["lowered"], t["raised"], t["strength"]))
    else:
        st.write(t["no_factors"])

    st.subheader(t["scores"], anchor=False)
    st.html(score_bars(result["scores"], level, t["levels"]))
    st.caption(t["scores_note"])

    # Height and weight stand in for BMI, and men are not asked about menstruation.
    not_asked = {"BMI", "Age_First_Menstruation"} if male else {"BMI"}
    blank = sum(payload[f] is None for f in QUESTIONNAIRE if f not in not_asked)
    if blank:
        st.warning(t["blank"].format(n=blank))
    if result["ignored_labs"]:
        st.warning(t["ignored_labs"])

    edit, again = st.columns(2)
    edit.button(t["edit"], on_click=go_to, args=(0,), width="stretch", key="edit")
    again.button(t["restart"], on_click=restart, width="stretch", key="restart")


# --- Page -------------------------------------------------------------------------
if state.section == "detection":
    st.title(DETECTION_TEXT[lang]["title"], anchor=False)
    detection_section(lang)
    st.stop()

st.title(t["title"], anchor=False)
if state.step == 0:
    st.write(t["intro"])
st.caption(t["research_only"])
# Open each step at the top. The step number makes the script run once per step.
st.html(f"<script>/* step {state.step} */ document.querySelector('.stMain')?.scrollTo(0, 0);</script>",
        unsafe_allow_javascript=True)
st.html(stepper(t["steps"], state.step, t["step_of"].format(n=state.step + 1, total=len(t["steps"]))))

if state.step == RESULT_STEP:
    result_step()
else:
    with st.container(border=True):
        question_step(state.step)
    navigation(state.step)

st.divider()
st.caption(t["disclaimer"])
