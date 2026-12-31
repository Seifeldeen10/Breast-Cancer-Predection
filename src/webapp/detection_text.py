"""English and Arabic text for the tumor check section."""

DETECTION_TEXT = {
    "en": {
        "title": "Breast Tumor Check",
        "intro": "See how a machine learning model tells benign (not cancer) from malignant (cancer) breast tumors, "
                 "using measurements of cells from a biopsy.",
        "research_only": "Research demo trained and tested on 569 real biopsy samples. It is not medical advice.",
        "choose": "Choose a patient",
        "choose_note": "These are real, anonymous patients that the model did not see during training.",
        "patient": "Patient {n}",
        "edit": "Change the measurements",
        "edit_note": "Each value is the average of the three largest cell measurements in the sample.",
        "range": "Range in the training data: {low} to {high}",
        "incomplete": "Fill in all ten measurements to see a result.",
        "predicted": "The model's answer",
        "levels": {"Benign": "Benign", "Malignant": "Malignant"},
        "confirmed": "Confirmed diagnosis for this patient: **{diagnosis}**",
        "changed": "You changed this patient's measurements, so there is no confirmed diagnosis to compare with.",
        "why": "What influenced this result",
        "why_note": "Compared with the average sample. Longer bars had more influence. "
                    "This describes how the model works, not medical causes.",
        "lowered": "Points to benign",
        "raised": "Points to malignant",
        "strength": ["(weak)", "(medium)", "(strong)"],
        "scores": "How strongly the model leans towards each answer",
        "scores_note": "These are model scores, not real chances. In testing, the model missed about {missed} of cancers.",
        "disclaimer": "Disclaimer: this research prototype must not be used to diagnose anyone. Only a doctor can read a "
                      "biopsy result. Data: Breast Cancer Wisconsin (Diagnostic), Wolberg, Mangasarian, Street and "
                      "Street, UCI Machine Learning Repository, CC BY 4.0. Values you enter are not saved.",
        "groups": {"size": "Cell size", "outline": "Cell outline", "texture": "Texture",
                   "smoothness": "Edge variation", "symmetry": "Asymmetry"},
        "group_notes": {"size": "Radius, perimeter and area", "outline": "How dented and irregular the edge is",
                        "texture": "How much the shade varies", "smoothness": "Small changes along the edge",
                        "symmetry": "How uneven the two halves are"},
        "measurements": {
            "radius": "Radius", "perimeter": "Perimeter", "area": "Area", "compactness": "Compactness",
            "concavity": "Depth of dents", "concave_points": "Number of dents",
            "fractal_dimension": "Edge complexity", "texture": "Texture", "smoothness": "Edge variation",
            "symmetry": "Asymmetry"},
    },
    "ar": {
        "title": "فحص أورام الثدي",
        "intro": "شاهد كيف يميّز نموذج تعلّم آلي بين أورام الثدي الحميدة (غير السرطانية) والخبيثة (السرطانية) "
                 "اعتمادًا على قياسات خلايا مأخوذة من خزعة.",
        "research_only": "نموذج بحثي جرى تدريبه واختباره على 569 عينة خزعة حقيقية، وليس نصيحة طبية.",
        "choose": "اختر حالة",
        "choose_note": "هذه بيانات حقيقية مجهولة الهوية لم يرها النموذج أثناء التدريب.",
        "patient": "الحالة {n}",
        "edit": "تعديل القياسات",
        "edit_note": "كل قيمة هي متوسط أكبر ثلاثة قياسات للخلايا في العينة.",
        "range": "النطاق في بيانات التدريب: من {low} إلى {high}",
        "incomplete": "أدخل القياسات العشرة كلها لعرض النتيجة.",
        "predicted": "إجابة النموذج",
        "levels": {"Benign": "حميد", "Malignant": "خبيث"},
        "confirmed": "التشخيص المؤكد لهذه الحالة: **{diagnosis}**",
        "changed": "لقد عدّلت قياسات هذه الحالة، لذلك لا يوجد تشخيص مؤكد للمقارنة.",
        "why": "ما الذي أثّر في هذه النتيجة",
        "why_note": "مقارنةً بمتوسط العينات. كلما طال الشريط زاد التأثير. "
                    "يوضح هذا طريقة عمل النموذج، وليس أسبابًا طبية.",
        "lowered": "يشير إلى حميد",
        "raised": "يشير إلى خبيث",
        "strength": ["بشكل طفيف", "بشكل متوسط", "بشكل قوي"],
        "scores": "مدى ميل النموذج إلى كل إجابة",
        "scores_note": "هذه درجات النموذج، وليست احتمالات فعلية. في الاختبار، لم يكتشف النموذج نحو {missed} من حالات السرطان.",
        "disclaimer": "إخلاء مسؤولية: يجب ألا يُستخدم هذا النموذج البحثي لتشخيص أي شخص. الطبيب وحده يستطيع قراءة نتيجة الخزعة. "
                      "البيانات: Breast Cancer Wisconsin (Diagnostic)، Wolberg, Mangasarian, Street and Street، "
                      "UCI Machine Learning Repository، CC BY 4.0. لا تُحفظ القيم التي تدخلها.",
        "groups": {"size": "حجم الخلايا", "outline": "حدود الخلايا", "texture": "الملمس",
                   "smoothness": "تباين الحافة", "symmetry": "عدم التماثل"},
        "group_notes": {"size": "نصف القطر والمحيط والمساحة", "outline": "مدى تعرّج الحافة وعدم انتظامها",
                        "texture": "مدى تفاوت درجات اللون", "smoothness": "التغيرات الصغيرة على طول الحافة",
                        "symmetry": "مدى اختلاف النصفين"},
        "measurements": {
            "radius": "نصف القطر", "perimeter": "المحيط", "area": "المساحة", "compactness": "التراص",
            "concavity": "عمق الانبعاجات", "concave_points": "عدد الانبعاجات",
            "fractal_dimension": "تعقيد الحافة", "texture": "الملمس", "smoothness": "تباين الحافة",
            "symmetry": "عدم التماثل"},
    },
}
SECTIONS = {
    "en": {"risk": "Risk questionnaire", "detection": "Tumor check"},
    "ar": {"risk": "استبيان الخطر", "detection": "فحص الأورام"},
}
