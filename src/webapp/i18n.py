"""English and Arabic text for the web app.

Model values (such as "Yes" or "Post") are never translated in the data. Only what the
user sees changes, so both languages give the same prediction.
"""

from src.webapp.form_config import BINARY_CONFIG, LAB_CONFIG, MULTI_CAT_CONFIG, NUMERIC_CONFIG

LANGUAGES = {"en": "English", "ar": "العربية"}

TEXT = {
    "en": {
        "title": "Breast Cancer Risk Prototype",
        "intro": "Answer a few questions to see how a machine learning model rates a risk profile, and why.",
        "research_only": "Research demo trained on synthetic data. It is not medical advice.",
        "step_of": "Step {n} of {total}",
        "steps": ["About you", "Reproductive history", "Medical history", "Lifestyle", "Lab values", "Your result"],
        "step_help": [
            "Age and gender are required. Everything else is optional, but more answers give a better prediction.",
            "Leave anything you are not sure about empty.",
            "Leave anything you are not sure about empty.",
            "Choose what best describes your usual habits.",
            "Optional. Enter all five to use the more accurate lab model. If any is missing, all five are ignored.",
            "",
        ],
        "male_reproductive": "These questions do not apply, so you can continue to the next step.",
        "choose": "Choose an answer",
        "back": "Back",
        "next": "Next",
        "see_result": "See my result",
        "edit": "Change my answers",
        "restart": "Start over",
        "missing": "Please fill in: {fields}",
        "bmi": "Your BMI is {bmi}",
        "predicted": "Predicted risk level",
        "levels": {"Not high": "Not high", "High": "High"},
        "not_high_note": "\"Not high\" covers both low and moderate risk in the dataset. It does not mean no risk.",
        "scores": "How strongly the model leans towards each answer",
        "scores_note": "These are model scores, not your real chance of having cancer.",
        "why": "What influenced this result",
        "why_note": "Compared with the average person in the dataset. Longer bars had more influence. "
                    "This describes how the model works, not medical causes.",
        "lowered": "Lowered risk",
        "raised": "Raised risk",
        "strength": ["slightly", "moderately", "strongly"],
        "no_factors": "None of your answers moved the result noticeably away from the average.",
        "skipped_key": "This result is less reliable because you skipped: {fields}",
        "not_enough": "Not enough answers",
        "not_enough_note": "Too many important questions were skipped, so the model cannot give a reliable result.",
        "answer_more": "Answer at least {n} of these to see a result:",
        "ignored_labs": "Some lab values were missing, so the ones you entered were not used.",
        "male_warning": "The dataset has very few men (248 of 30,000), so results for men are less reliable.",
        "disclaimer": "Disclaimer: this research prototype learned synthetic labels from the BCRSD_30K dataset. It is "
                      "not a validated estimate of real breast cancer risk and must not be used for medical decisions. "
                      "If you are worried about your health, speak to a doctor. Your answers are not saved.",
        "groups": {
            "Age_And_Menopause": "Age and menopause",
            "Body_Size": "Height, weight and BMI",
            "Pregnancy_History": "Pregnancy and breastfeeding",
        },
        "years": "{n} years",
    },
    "ar": {
        "title": "نموذج تجريبي لتقدير خطر سرطان الثدي",
        "intro": "أجب عن بعض الأسئلة لترى كيف يقيّم نموذج تعلّم آلي مستوى الخطر، ولماذا.",
        "research_only": "نموذج بحثي تدرّب على بيانات اصطناعية، وليس نصيحة طبية.",
        "step_of": "الخطوة {n} من {total}",
        "steps": ["معلومات عنك", "التاريخ الإنجابي", "التاريخ الطبي", "نمط الحياة", "نتائج التحاليل", "النتيجة"],
        "step_help": [
            "العمر والجنس مطلوبان. بقية الأسئلة اختيارية، لكن كلما زادت الإجابات تحسّن التوقع.",
            "اترك أي سؤال لست متأكدًا من إجابته فارغًا.",
            "اترك أي سؤال لست متأكدًا من إجابته فارغًا.",
            "اختر ما يصف عاداتك المعتادة بشكل أفضل.",
            "اختياري. أدخل القيم الخمس كلها لاستخدام نموذج التحاليل الأكثر دقة. إذا نقصت أي قيمة فلن تُستخدم القيم الخمس.",
            "",
        ],
        "male_reproductive": "لا تنطبق هذه الأسئلة هنا، ويمكنك الانتقال إلى الخطوة التالية.",
        "choose": "اختر إجابة",
        "back": "السابق",
        "next": "التالي",
        "see_result": "عرض النتيجة",
        "edit": "تعديل الإجابات",
        "restart": "البدء من جديد",
        "missing": "يرجى إكمال: {fields}",
        "bmi": "مؤشر كتلة الجسم: {bmi}",
        "predicted": "مستوى الخطر المتوقع",
        "levels": {"Not high": "غير مرتفع", "High": "مرتفع"},
        "not_high_note": "تشمل نتيجة «غير مرتفع» مستويي الخطر المنخفض والمتوسط في البيانات، ولا تعني عدم وجود خطر.",
        "scores": "مدى ميل النموذج إلى كل إجابة",
        "scores_note": "هذه درجات النموذج، وليست احتمال إصابتك الفعلي بالسرطان.",
        "why": "ما الذي أثّر في هذه النتيجة",
        "why_note": "مقارنةً بمتوسط الأشخاص في البيانات. كلما طال الشريط زاد التأثير. "
                    "يوضح هذا طريقة عمل النموذج، وليس أسبابًا طبية.",
        "lowered": "خفّض الخطر",
        "raised": "رفع الخطر",
        "strength": ["بشكل طفيف", "بشكل متوسط", "بشكل قوي"],
        "no_factors": "لم تُبعد أيٌّ من إجاباتك النتيجة عن المتوسط بشكل ملحوظ.",
        "skipped_key": "هذه النتيجة أقل موثوقية لأنك لم تُجب عن: {fields}",
        "not_enough": "الإجابات غير كافية",
        "not_enough_note": "لم تُجب عن عدد كبير من الأسئلة المهمة، لذلك لا يستطيع النموذج تقديم نتيجة موثوقة.",
        "answer_more": "عدد الأسئلة المطلوب الإجابة عنها من القائمة التالية لعرض النتيجة: {n} على الأقل",
        "ignored_labs": "بعض نتائج التحاليل ناقصة، لذلك لم تُستخدم القيم التي أدخلتها.",
        "male_warning": "تحتوي البيانات على عدد قليل جدًا من الرجال (248 من 30,000)، لذا فالنتائج الخاصة بهم أقل موثوقية.",
        "disclaimer": "إخلاء مسؤولية: تعلّم هذا النموذج البحثي من تصنيفات اصطناعية في بيانات BCRSD_30K. وهو ليس تقديرًا "
                      "معتمدًا لخطر الإصابة الفعلي بسرطان الثدي، ويجب ألا يُستخدم في القرارات الطبية. إذا كنت قلقًا بشأن "
                      "صحتك فاستشر طبيبًا. لا تُحفظ إجاباتك.",
        "groups": {
            "Age_And_Menopause": "العمر وانقطاع الطمث",
            "Body_Size": "الطول والوزن ومؤشر كتلة الجسم",
            "Pregnancy_History": "الحمل والرضاعة الطبيعية",
        },
        "years": "العمر {n}",
    },
}

# Feature: (label, help). Lab help text is built from the dataset range.
AR_FIELDS = {
    "Age": ("العمر (بالسنوات)", "من 18 إلى 100 سنة."),
    "Gender": ("الجنس", ""),
    "Height_cm": ("الطول (سم)", ""),
    "Weight_kg": ("الوزن (كجم)", ""),
    "Menopausal_Status": ("حالة انقطاع الطمث", "هل انقطعت الدورة الشهرية نهائيًا؟"),
    "Age_First_Menstruation": ("العمر عند أول دورة شهرية", ""),
    "Parity": ("عدد الولادات", "عدد حالات الحمل المكتملة."),
    "Age_First_Pregnancy": ("العمر عند أول حمل", ""),
    "Breastfeeding_History": ("مدة الرضاعة الطبيعية", "إجمالي المدة لجميع الأطفال."),
    "Hormone_Replacement_Therapy": ("العلاج الهرموني التعويضي", "استخدام حالي أو سابق بعد انقطاع الطمث."),
    "Oral_Contraceptive_Use": ("حبوب منع الحمل", "استخدام منتظم حالي أو سابق."),
    "Family_History": ("تاريخ عائلي للإصابة بسرطان الثدي", "إصابة الأم أو الأخت أو الابنة."),
    "BRCA_Mutation": ("طفرة جينية في BRCA", "نتيجة فحص جيني إيجابية لطفرة BRCA1 أو BRCA2."),
    "Previous_Benign_Breast_Disease": ("مرض حميد سابق في الثدي", "مثل الورم الغدي الليفي أو الكيس، بتشخيص مؤكد."),
    "Previous_Radiation_Exposure": ("علاج إشعاعي سابق للصدر", ""),
    "Breast_Density": ("كثافة الثدي في صورة الماموجرام", "تجدها في تقرير الماموجرام: من A (الأقل كثافة) إلى D (الأعلى كثافة)."),
    "Diabetes": ("مرض السكري", ""),
    "Hypertension": ("ارتفاع ضغط الدم", ""),
    "Smoking_Status": ("التدخين", ""),
    "Alcohol_Intake": ("تناول الكحول", ""),
    "Physical_Activity": ("النشاط البدني", ""),
    "Diet_Quality": ("جودة النظام الغذائي", ""),
    "Stress_Level": ("مستوى التوتر", ""),
    "Sleep_Hours": ("متوسط ساعات النوم ليلًا", ""),
    "Estrogen_Level": ("مستوى الإستروجين", ""),
    "Progesterone_Level": ("مستوى البروجستيرون", ""),
    "CA15_3": ("CA 15-3", ""),
    "CEA_Level": ("CEA", ""),
    "Genomic_Risk_Score": ("درجة الخطر الجيني", ""),
}

# Answers whose stored value needs friendlier wording.
EN_OPTIONS = {
    "Menopausal_Status": {"Pre": "Before menopause", "Post": "After menopause"},
    "Breast_Density": {"A": "A: almost entirely fatty", "B": "B: scattered density",
                       "C": "C: heterogeneously dense", "D": "D: extremely dense"},
    "Breastfeeding_History": {"No": "Did not breastfeed", "Short (<6 months)": "Under 6 months",
                              "Moderate (6-12 months)": "6 to 12 months", "Long (>12 months)": "Over 12 months"},
}
_AR_YES_NO = {"No": "لا", "Yes": "نعم"}
_AR_LEVEL = {"None": "لا يوجد", "Low": "منخفض", "Moderate": "متوسط", "High": "مرتفع"}
AR_OPTIONS = {
    "Gender": {"Female": "أنثى", "Male": "ذكر"},
    "Menopausal_Status": {"Pre": "قبل انقطاع الطمث", "Post": "بعد انقطاع الطمث"},
    "Breastfeeding_History": {"No": "بدون رضاعة طبيعية", "Short (<6 months)": "أقل من 6 أشهر",
                              "Moderate (6-12 months)": "من 6 إلى 12 شهرًا", "Long (>12 months)": "أكثر من 12 شهرًا",
                              "Not Applicable": "لا ينطبق"},
    "Smoking_Status": {"Never": "لم أدخّن مطلقًا", "Former": "مدخّن سابق", "Current": "مدخّن حاليًا"},
    "Alcohol_Intake": _AR_LEVEL,
    "Physical_Activity": _AR_LEVEL,
    "Stress_Level": _AR_LEVEL,
    "Diet_Quality": {"Poor": "ضعيفة", "Fair": "مقبولة", "Good": "جيدة"},
    "Breast_Density": {"A": "A: دهنية بالكامل تقريبًا", "B": "B: كثافة متفرقة",
                       "C": "C: كثيفة بشكل متباين", "D": "D: كثيفة جدًا"},
    **{name: _AR_YES_NO for name in BINARY_CONFIG if name not in ("Gender", "Menopausal_Status")},
}

FIELD_CONFIG = {**NUMERIC_CONFIG, **BINARY_CONFIG, **MULTI_CAT_CONFIG, **LAB_CONFIG}


def field_label(name: str, lang: str) -> str:
    if lang == "ar":
        return AR_FIELDS[name][0]
    cfg = FIELD_CONFIG[name]
    unit = cfg.get("unit")
    return f"{cfg['label']} ({unit})" if unit in ("years", "cm", "kg", "hours") else cfg["label"]


def field_help(name: str, lang: str) -> str | None:
    cfg = FIELD_CONFIG[name]
    if lang == "en":
        return cfg["help"]
    if name in LAB_CONFIG:
        low, high = cfg["data_range"]
        return f"نطاق القيم في البيانات: من {low} إلى {high}."
    return AR_FIELDS[name][1] or None


def option_label(name: str, value: str, lang: str) -> str:
    return (AR_OPTIONS if lang == "ar" else EN_OPTIONS).get(name, {}).get(value, value)
