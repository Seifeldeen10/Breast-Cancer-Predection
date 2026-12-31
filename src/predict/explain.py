"""Explain a prediction by how much each answer moved it towards higher risk.

The models are linear, so the log-odds of "High" split exactly into one part per
input. Each part is measured against the average training record: a
positive effect raised the predicted risk and a negative effect lowered it.
"""

import numpy as np
import pandas as pd

# Inputs that overlap are explained together. Taken alone they can point in opposite
# directions, for example being young lowers risk while being pre-menopausal raises it.
GROUPS = {
    "Age_And_Menopause": ["Age", "Menopausal_Status"],
    "Body_Size": ["Height_cm", "Weight_kg", "BMI"],
    "Pregnancy_History": ["Parity", "Age_First_Pregnancy", "Breastfeeding_History"],
}
_GROUP_OF = {feature: group for group, members in GROUPS.items() for feature in members}


def input_effects(model, frame: pd.DataFrame, average_inputs) -> pd.Series:
    """Return the effect of every input column, answered or not."""
    preprocess, clf = model.named_steps["preprocess"], model.named_steps["clf"]
    # A two-class model stores one set of weights, which point to the second class.
    weights = clf.coef_[0] if clf.classes_[1] == "High" else -clf.coef_[0]
    effects = weights * (preprocess.transform(frame)[0] - np.asarray(average_inputs))

    # Map each transformed column back to the question it came from.
    source = []
    for name, transformer, columns in preprocess.transformers_:
        if name == "num":
            source += list(columns)
        elif name == "cat":
            for column, categories in zip(columns, transformer.named_steps["onehot"].categories_):
                source += [column] * len(categories)
    return pd.Series(effects).groupby(source).sum()


def explain(model, frame: pd.DataFrame, average_inputs) -> list[dict]:
    """Return ``{"factor", "effect"}`` for each answered factor, largest effect first."""
    effects = input_effects(model, frame, average_inputs)
    factor_of = [_GROUP_OF.get(column, column) for column in effects.index]
    totals = effects.groupby(factor_of).sum()
    answered = {_GROUP_OF.get(c, c) for c in frame.columns if frame[c].notna().iloc[0]}
    factors = [{"factor": f, "effect": float(e)} for f, e in totals.items() if f in answered]
    return sorted(factors, key=lambda item: -abs(item["effect"]))
