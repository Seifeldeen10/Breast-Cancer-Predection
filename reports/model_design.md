# Model Design Notes

## Task

Predict `Breast_Cancer_Risk` (`Low`, `Moderate`, `High`) from the synthetic BCRSD-30K dataset.

## Why there are two models

The first version trained one random forest on 30 inputs and reported 88% accuracy. The web form never asked for five of those inputs (estrogen, progesterone, CA 15-3, CEA and the genomic risk score), so the app filled them with median values. Three of them were the model's most important inputs.

Measured on the same 6,000 test records:

| Setup | Accuracy | High-risk cases caught |
|---|---|---|
| Old model, all 30 inputs | 88.4% | 84.0% |
| Old model, as the app used it | 32.2% | 2.1% |
| New questionnaire model | 63.9% | 72.1% |
| New lab model, all 30 inputs | 88.0% | 86.5% |

The app now chooses a model that matches the values it actually has.

## Inputs

- **Questionnaire (25):** listed in `config/pre_risk_features.yaml`.
- **Labs (5):** used only when all five are present.
- **Excluded:** `Patient_ID`, `Cancer_Severity`, and all tumor, imaging-result and receptor columns, because they describe a tumor or its diagnosis.

## Data fix

pandas reads the text "None" as missing by default. In `Alcohol_Intake`, "None" means a non-drinker and covers 13,536 of the 30,000 records. `src/data.py` now keeps it as a category, and the form offers it as an answer.

`reports/eda_summary.*` was generated before this fix and still counts these values as missing.

## Training

- Stratified 80/20 split, random seed 42.
- Numeric inputs: median imputation and scaling. Categorical inputs: most frequent value and one-hot encoding.
- Balanced class weights, to catch more high-risk cases.
- Logistic regression, random forest and gradient boosting compared with 5-fold cross-validation on the training split.
- The simplest model within 0.01 macro-F1 of the best is selected.
- The new models' test results are computed once, after selection.

## Explanations

- Each input's effect is its weight for "High" minus its weight for "Low", multiplied by its distance from the training average. `tests/test_explain.py` checks that the effects add up to the model's own score.
- Overlapping inputs are combined, because alone they can mislead. For example, being young lowers the result while being pre-menopausal raises it.
- Only answered questions are shown. Effects below 0.1 are hidden, and at most seven factors are listed.
- The words "slightly", "moderately" and "strongly" change at effects of 0.75 and 2. These cut-offs are presentation choices, not clinical thresholds.
