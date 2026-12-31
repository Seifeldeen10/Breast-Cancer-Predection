# Model Design Notes

## Task

Predict whether a profile is high risk or not, from the synthetic BCRSD-30K dataset. The dataset's `Low` and `Moderate` levels are merged into "Not high".

### Why two answers instead of three

The first redesign predicted all three levels and reached 63.9% from the questionnaire. Stronger models did not help, and most mistakes were between neighboring levels. Asking only about high risk is an easier question that the answers can support better:

| Questionnaire model, 6,000 test records | Accuracy | Always guessing the most common answer | High-risk cases caught |
|---|---|---|---|
| Three levels | 63.9% | 44.0% | 72.1% |
| High or not | 81.6% | 75.0% | 79.3% |

The two accuracies are not directly comparable, because the questions differ. Without class weights the model reached 85% in cross-validation but caught only 59% of high-risk cases, so balanced weights were kept.

Both versions were measured on the same test split. The change was chosen from cross-validation on the training split only.

## Why there are two models

The first version trained one random forest on 30 inputs and reported 88% accuracy. The web form never asked for five of those inputs (estrogen, progesterone, CA 15-3, CEA and the genomic risk score), so the app filled them with median values. Three of them were the model's most important inputs.

Measured on the same 6,000 test records, while the models still predicted three levels:

| Setup | Accuracy | High-risk cases caught |
|---|---|---|
| Old model, all 30 inputs | 88.4% | 84.0% |
| Old model, as the app used it | 32.2% | 2.1% |
| Questionnaire model | 63.9% | 72.1% |
| Lab model, all 30 inputs | 88.0% | 86.5% |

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

- Each input's effect is its weight towards "High", multiplied by its distance from the training average. `tests/test_explain.py` checks that the effects add up to the model's own score.
- Overlapping inputs are combined, because alone they can mislead. For example, being young lowers the result while being pre-menopausal raises it.
- Only answered questions are shown. Effects below 0.1 are hidden, and at most seven factors are listed.
- The words "slightly", "moderately" and "strongly" change at effects of 0.75 and 2. These cut-offs are presentation choices, not clinical thresholds.

## Would a stronger model help the questionnaire?

Not noticeably with this dataset. With three levels, on the training split, 5-fold cross-validation gave 64% for logistic regression, 64% for a neural network, 63% for gradient boosting and 62% for extra trees. Training on 24,000 records instead of 8,000 added about 1 point.

## Tumor check

- **Data:** Breast Cancer Wisconsin (Diagnostic), 569 real samples, 212 of them malignant.
- **Inputs:** the ten "worst" measurements. In cross-validation they scored 97.1%, against 97.3% for all 30 and 93.1% for the ten averages, and they keep the form short.
- **Model:** logistic regression with balanced class weights. A support vector machine was not better and a random forest scored lower.
- **Test split:** 114 samples, stratified, random seed 42. A quick feasibility check used all 569 samples with 30 inputs before this split was made, so the held-out result is not fully independent.
- **Examples in the app:** three test samples: the typical benign one, the typical malignant one, and the one the model is least sure about.
- **Explanations:** related measurements are grouped, because radius, perimeter and area nearly repeat each other.

## Skipped questions

The pipeline fills a missing answer with the most common one, which is "No" for family history. With 10 random questions skipped, this version kept 80% accuracy but caught only 36% of high-risk cases.

- **Average instead of most common:** a skipped question now gets the average training input, so it neither raises nor lowers the result.
- **Key questions:** nine questions each lower the high-risk cases caught when skipped (cross-validation on the training split). Skipping all the others changes almost nothing.
- **Limit of two:** in cross-validation, two skipped key questions still catch 71% of high-risk cases. With three it falls to 66%, and "High" is right only about half the time. Past the limit the app shows no level.
