# Breast Cancer Risk Prediction Prototype

A machine learning web app with two sections, in **English and Arabic**:

- **Risk questionnaire:** predicts whether a profile is high risk or not from health questions.
- **Tumor check:** classifies a tumor as benign or malignant from biopsy cell measurements.

Both explain what influenced the result. Built with Python, scikit-learn and Streamlit.

> **Research prototype only.** The risk models are trained on synthetic data and do not estimate real-world risk. The tumor model is trained on a small set of real samples. None of them may be used for screening, diagnosis or treatment decisions.

## Features

- **Step-by-step form** with six short steps that also works on phones.
- **Explained predictions** showing which answers raised or lowered the result, and how strongly.
- **Two risk models:** one for the questionnaire alone, and a more accurate one when lab values are available.
- **Tumor check with real patients:** try three patients the model never saw, compare with the confirmed diagnosis, and change the measurements.
- **English and Arabic**, with a full right-to-left layout. Both languages give identical predictions.
- **Clear limits:** the app gives no risk level when too many key questions are skipped, and says that it is not medical advice.

## Results

### Risk questionnaire

Measured once on 6,000 held-out synthetic records (20% of the data), with every question answered:

| Model | Inputs | Accuracy | High-risk cases caught | Correct when it says "High" | ROC AUC |
|---|---|---|---|---|---|
| Questionnaire | 25 | 81.6% | 79.3% | 59.9% | 0.896 |
| With lab values | 30 | 92.8% | 93.1% | 80.8% | 0.985 |

Always guessing "Not high" would score 75.0%. An earlier version predicted three levels (Low, Moderate, High) and scored 63.9% from the questionnaire. "Not high" now covers Low and Moderate. Full metrics are in [`models/metrics.json`](models/metrics.json).

### Tumor check

569 real samples, using 10 of the 30 available measurements:

| Measured on | Accuracy | Cancers caught | ROC AUC |
|---|---|---|---|
| Cross-validation (455 training samples, 5 folds, 10 repeats) | 97.0% | 96.1% | 0.991 |
| Held-out test (114 samples) | 99.1% | 97.6% | 0.997 |

The test set is small, so the cross-validation result is the safer one to quote. Always guessing "Benign" would score 63.2%. Full metrics are in [`models/detection_metrics.json`](models/detection_metrics.json).

The two sections answer different questions, so their accuracy should not be compared.

## How the risk questionnaire works

1. The user answers questions about themselves, their reproductive and medical history, and their lifestyle. BMI is calculated, and questions that do not apply are skipped.
2. If all five lab values are entered, the **lab model** is used. Otherwise the **questionnaire model** is used, so missing lab values are never guessed.
3. The app shows the risk level and what influenced it. Neither section shows the model's score, because a figure such as "99%" could be mistaken for a real chance of cancer.

Inputs are processed in memory and are not saved.

### Skipped questions

Nine questions carry most of the information, such as family history, BRCA and smoking. A skipped question counts as the average person's answer, not as "No". If more than two of the nine are skipped, the app asks for more answers instead of showing a level.

| Key questions skipped (random, 6,000 test records) | Accuracy | High-risk cases caught |
|---|---|---|
| 0 | 81.6% | 79.3% |
| 1 | 80.8% | 76.9% |
| 2 | 79.2% | 73.3% |
| 3 or more | No level shown | No level shown |

### How predictions are explained

All models are linear, so each score (as log-odds) splits exactly into one part per answer. Each part is compared with the average person in the training data. Overlapping answers, such as age and menopause, are shown as one factor. The explanation describes the model, not medical causes.

Logistic regression, random forest and gradient boosting are compared with 5-fold cross-validation. The simplest model within 0.01 macro-F1 of the best is selected, which is logistic regression in both cases. See the [design notes](reports/model_design.md) for details.

## Quick start

Requires Python 3.11 or newer. Tested on Python 3.12.

```bash
git clone https://github.com/Seifeldeen10/Breast-Cancer-Predection.git
cd Breast-Cancer-Predection
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run src/webapp/app.py
```

The trained models are included, so the dataset is not needed to run the app.

## Retrain the models

1. Download `BCRSD_30K.csv` from [Kaggle](https://www.kaggle.com/datasets/gowtha69/breast-cancer-risk-and-severity-dataset) and place it in `data/raw/`.
2. Run:

```bash
python -m src.train.train_pre_model
```

This replaces both risk models and `models/metrics.json`.

The tumor model needs no download, because its dataset comes with scikit-learn:

```bash
python -m src.train.train_detection_model
```

## Run the tests

```bash
python -m pytest
```

The tests cover the models, the reported metrics, the explanations, the translations and the app itself in both languages. Tests that need the dataset are skipped if it is not downloaded.

## Project structure

```
config/              Feature lists and input schema
models/              Trained models and metrics
reports/             Dataset audit, exploratory analysis and design notes
src/audit/           Dataset quality report generator
src/eda/             Exploratory analysis
src/train/           Model training and evaluation
src/predict/         Prediction and explanation logic
src/webapp/          Streamlit app, results page and translations
tests/               Automated tests
```

To audit another CSV, TSV or Excel file: `python -m src.audit.audit path/to/file.csv`

## Limitations

- **Synthetic risk data.** Labels were generated by rules, so the results say nothing about performance on real patients.
- **The questionnaire model is modest.** It misses about 21% of high-risk cases, and about 4 in 10 of its "High" results are false alarms.
- **Lab values may give the answer away.** CA 15-3 and CEA are tumor markers, so they can reflect existing disease instead of future risk.
- **Few men in the data.** Only 248 of 30,000 records are men, so their results are less reliable. The app says so.
- **The tumor data is small and old.** It has 569 samples from Wisconsin, published in 1995. The model misses about 4% of cancers, and other hospitals could get different results.
- **Scores are not probabilities.** Class weighting helps the models catch high-risk cases, but the percentages are not calibrated.

## Datasets

| Dataset | Records | Real patients? | Used for |
|---|---|---|---|
| Breast Cancer Risk and Severity (BCRSD-30K) | 30,000 | No, synthetic | Training and testing both risk models |
| Breast Cancer Wisconsin (Diagnostic) | 569 | Yes | Training and testing the tumor check |
| [Breast Cancer Dataset](https://www.kaggle.com/datasets/emmanuelighwaya/breast-cancer-dataset) | 5,000 | Not verified | Early data audit only (`reports/`). No model was trained on it |

## License and data

Code: MIT License.

- Risk questionnaire: *Breast Cancer Risk and Severity Dataset (BCRSD-30K)* by Gowtham Kathirvel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Tumor check: [*Breast Cancer Wisconsin (Diagnostic)*](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic) by William Wolberg, Olvi Mangasarian, Nick Street and W. Street, UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
