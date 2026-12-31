"""The tumor check section: example patients, editable measurements, then a result."""

import streamlit as st

from src.predict.detect import MEASUREMENTS, detect, load_detection_metrics
from src.webapp.detection_text import DETECTION_TEXT
from src.webapp.results import factor_chart, result_card, score_bars

LEVELS = ["Benign", "Malignant"]
state = st.session_state


def load_example(number: int) -> None:
    state.cells = dict(load_detection_metrics()["examples"][number]["values"])
    state.example = number
    # Let the inputs start again from the new values.
    for key in [k for k in state if isinstance(k, str) and k.startswith("cell:")]:
        del state[key]


def measurement_input(name: str, lang: str, t: dict) -> None:
    low, high = load_detection_metrics()["ranges"][name]
    whole = high > 100
    key = f"cell:{name}:{lang}"
    if key not in state:
        state[key] = state.cells[name]
    state.cells[name] = st.number_input(
        t["measurements"][name], min_value=0.0, max_value=round(high * 1.5, 2), value=None, key=key,
        step=1.0 if whole else 0.1 if high > 10 else 0.01, format="%.1f" if whole else "%.2f" if high > 10 else "%.3f",
        help=t["range"].format(low=f"{low:.3g}" if low < 100 else f"{low:.0f}",
                               high=f"{high:.3g}" if high < 100 else f"{high:.0f}"))


def show_result(t: dict) -> None:
    if any(state.cells[m] is None for m in MEASUREMENTS):
        st.info(t["incomplete"])
        return
    result = detect(state.cells)
    prediction = result["prediction"]
    example = load_detection_metrics()["examples"][state.example]
    st.html(result_card(t["predicted"], prediction, t["levels"], LEVELS))
    if state.cells == example["values"]:
        st.write(t["confirmed"].format(diagnosis=t["levels"][example["diagnosis"]]))
    else:
        st.caption(t["changed"])

    st.subheader(t["why"], anchor=False)
    st.caption(t["why_note"])
    factors = [(t["groups"][f["factor"]], t["group_notes"][f["factor"]], f["effect"]) for f in result["factors"]]
    st.html(factor_chart(factors, t["lowered"], t["raised"], t["strength"]))

    st.subheader(t["scores"], anchor=False)
    st.html(score_bars(result["scores"], prediction, t["levels"], LEVELS))
    missed = 1 - load_detection_metrics()["cross_validation"]["cancers_caught"]
    st.caption(t["scores_note"].format(missed=f"{missed:.0%}"))


def detection_section(lang: str) -> None:
    t = DETECTION_TEXT[lang]
    if "cells" not in state:
        load_example(0)
    st.write(t["intro"])
    st.caption(t["research_only"])

    with st.container(border=True):
        st.subheader(t["choose"], anchor=False)
        st.caption(t["choose_note"])
        for number, column in enumerate(st.columns(3)):
            column.button(
                t["patient"].format(n=number + 1), key=f"example{number}", width="stretch",
                on_click=load_example, args=(number,), type="primary" if state.example == number else "secondary")
        with st.expander(t["edit"]):
            st.caption(t["edit_note"])
            for start in range(0, len(MEASUREMENTS), 2):
                for name, column in zip(MEASUREMENTS[start:start + 2], st.columns(2)):
                    with column:
                        measurement_input(name, lang, t)
    show_result(t)
    st.divider()
    st.caption(t["disclaimer"])
