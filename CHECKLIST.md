# CHECKLIST
الحالة NOT VERIFIED حتى نرى دليل النجاح.

| ID | المتطلب | طريقة الاختبار | النتيجة المتوقعة | الملف | الدليل | النتيجة الملاحظة | الحالة |
|---|---|---|---|---|---|---|---|
| R-ق1 | ق1: الأرقام والمبالغ: حرج | إدخال: خمسين ← خمسة؛ وحالة: خمسين = 50 ليس خطأ | حرج | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق2 | ق2: النفي: حرج | إدخال: ما نحبش ← نحب؛ وحالة: ما نحبش = مانحبش ليس خطأ | حرج | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق3 | ق3: أسماء المدن والمؤسسات: مهم | إدخال: صفاقس ← صفاء؛ وحالة: STEG = الستاغ ليس خطأ | مهم | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق4 | ق4: الكلمات الفرنسية: بسيط أو متوسط | إدخال: facture ← فاكتور؛ وحالة: ضاعت الكلمة أو تغير معناها: متوسط | بسيط | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق5 | ق5: الإملاء المعتمد برشا | إدخال: برشا ← برشة؛ وحالة: برشا ← برشت: متوسط | بسيط | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق6 | ق6: الكلمات المحلية | إدخال: ياسر ← برشا؛ وحالة: ضاعت أو تغير معناها: مهم | متوسط | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق7 | ق7: عدة أخطاء: أعلى درجة | إدخال: خطأ رقم وخطأ إملاء؛ وحالة: درجتان متساويتان: نفس الدرجة | حرج | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق8 | ق8: لا نتيجة نهائية دون موافقة المستعمل | إدخال: human_validated فارغ؛ وحالة: حكم مرفوض: لا يظهر | لا تظهر في النتائج النهائية | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق9 | ق9: Python يحسب WER وCER والأرقام | إدخال: نفس الملف مرتين؛ وحالة: جملة ناتجة فارغة | نفس الأرقام | tests/ | - | - | ☐ NOT VERIFIED |
| R-ق10 | ق10: فشل Groq: الحالة error | إدخال: انقطاع الاتصال؛ وحالة: نفاد الحد اليومي: يتوقف التشغيل | error وليس passed | tests/ | - | - | ☐ NOT VERIFIED |
| S-01 | المفتاح خارج Git والسجلات | البحث في الملفات وتاريخ Git | لا سر ظاهر | .gitignore | `scripts.scan_secrets` | لا مفتاح في الملفات؛ تاريخ Git لم يوجد بعد | ☐ NOT VERIFIED (جزئي) |
| S-02 | مقاومة prompt injection من CSV | جملة تحوي تعليمات | تعامل كبيانات | agents/ | - | - | ☐ NOT VERIFIED |
| S-03 | رفض بيانات تشبه رقم هاتف | صف تجريبي برقم مختلق | يُرفض أو يُخفى | tools/ | `py -m uv run pytest -q` (PC المستعمل 2026-12-23) | 33 passed، يُرفض | ☑ passed |
| S-04 | التحقق من رد النموذج | رد غير صالح | محاولات محدودة ثم error | agents/ | - | - | ☐ NOT VERIFIED |
| S-05 | سجل الموافقات | الموافقة على حكم | سطر بالتاريخ | orchestration/ | - | - | ☐ NOT VERIFIED |
| S-06 | فحص ثغرات المكتبات | أداة فحص قبل النشر | لا ثغرة حرجة معروفة | pyproject.toml | `py -m uv run pip-audit` (PC المستعمل 2026-12-23) | No known vulnerabilities | ☑ passed |
| S-07 | أخطاء دون تفاصيل داخلية | إدخال ملف فاسد | رسالة واضحة دون stack trace | scripts/ | - | - | ☐ NOT VERIFIED |
| O-01 | انتظار 429 والاستئناف | محاكاة 429 | استئناف دون تكرار | orchestration/ | - | - | ☐ NOT VERIFIED |
| O-02 | البديل عند تعذر النموذج الأساسي | محاكاة فشل | استعمال البديل مرة محدودة | orchestration/ | - | - | ☐ NOT VERIFIED |
| O-03 | قياس tokens وP95 | تشغيل تجريبي | تقرير | orchestration/ | - | - | ☐ NOT VERIFIED |
| O-04 | Golden dataset (24 حالة على الأقل) | عد الحالات وأنواعها | عادية وغامضة وحدية وعدائية | evals/ | - | - | ☐ NOT VERIFIED |
| O-05 | تحليل الأخطاء | مراجعة الفاشلة | كل عيب مصحح يصير test | evals/ | - | - | ☐ NOT VERIFIED |
| O-06 | إصدارات prompts والنماذج والرجوع | الرجوع لنسخة سابقة | تعمل | prompts/library/ | - | - | ☐ NOT VERIFIED |
| O-07 | GitHub Actions دون مفتاح | push تجريبي | الاختبارات الحتمية تنجح | .github/workflows/ | - | - | ☐ NOT VERIFIED |
| O-08 | Star Schema وDAX | مقارنة Power BI بـ Python | أرقام متطابقة | powerbi/ | - | - | ☐ NOT VERIFIED |
| O-09 | README بالإنجليزية والفرنسية مع الحدود | قراءة شخص غير مطور | يفهم ويشغل | README.md | - | - | ☐ NOT VERIFIED |
| V-01 | fichier CSV correct accepté | test_valid_file + sample.csv | accepté | tools/ | `py -m uv run pytest -q` (PC de l'utilisateur, 2026-12-23) | 19 passed | ☑ passed |
| V-02 | colonne manquante refusée | test_missing_column | refusé, colonne nommée | tools/ | `py -m uv run pytest -q` (PC de l'utilisateur, 2026-12-23) | 19 passed | ☑ passed |
| V-03 | reference_text vide refusé | test_bad_row | refusé, ligne indiquée | tools/ | `py -m uv run pytest -q` (PC de l'utilisateur, 2026-12-23) | 19 passed | ☑ passed |
| V-04 | hypothesis_text vide accepté | test_empty_hypothesis_accepted | accepté | tools/ | `py -m uv run pytest -q` (PC de l'utilisateur, 2026-12-23) | 19 passed | ☑ passed |
| V-05 | clip_id en double ou vide, fichier sans ligne | test_duplicate_id, test_bad_row, test_no_rows | refusé | tools/ | `py -m uv run pytest -q` (PC de l'utilisateur, 2026-12-23) | 19 passed | ☑ passed |
| V-06 | period_week mal écrit refusé | test_bad_row | refusé | tools/ | `py -m uv run pytest -q` (PC de l'utilisateur, 2026-12-23) | 19 passed | ☑ passed |
| V-07 | human_validated : true, false ou vide | test_human_validated, test_bad_row | autres valeurs refusées | tools/ | `py -m uv run pytest -q` (PC de l'utilisateur, 2026-12-23) | 19 passed | ☑ passed |
| M-01 | WER حسب أمثلة معايير Phase 4 | tests/test_metrics.py | 20% و50% و25% و100% و0% | tools/ | `py -m uv run pytest -q` (PC المستعمل 2026-12-23) | 49 passed | ☑ passed |
| M-02 | الكتابات المقبولة A إلى E | tests/test_metrics.py | WER مصحح 0% والخام أكبر | tools/ | `py -m uv run pytest -q` (PC المستعمل 2026-12-23) | 49 passed | ☑ passed |
| M-03 | WER الأسبوعي من مجموع الأخطاء | tests/test_metrics.py | مجموع الأخطاء / مجموع الكلمات | tools/ | `py -m uv run pytest -q` (PC المستعمل 2026-12-23) | 49 passed | ☑ passed |
| M-04 | تنبيه اختلاف الأرقام | tests/test_metrics.py | 50 مقابل 5 ينبه | tools/ | `py -m uv run pytest -q` (PC المستعمل 2026-12-23) | 49 passed | ☑ passed |
| A-01 | لا استدعاء دون خطأ | tests/test_agents.py | 0 طلب | agents/ | `pytest` (PC المستعمل) | 62 passed | ☑ passed |
| A-02 | الأرقام والنفي حرجة من Python | tests/test_agents.py | critical | agents/ | `pytest` (PC المستعمل) | 62 passed | ☑ passed |
| A-03 | رد غير صالح: محاولتان ثم error | tests/test_agents.py | 3 طلبات | agents/ | `pytest` (PC المستعمل) | 62 passed | ☑ passed |
| A-04 | انتظار الحد القصير والتوقف عند الحد اليومي | tests/test_agents.py | استئناف الاستدعاء أو توقف | agents/ | `pytest` (PC المستعمل) | 62 passed | ☑ passed |
| A-05 | الملخص لا يخترع أرقاماً | tests/test_agents.py | يُرفض | agents/ | `pytest` (PC المستعمل) | 62 passed | ☑ passed |
| A-06 | استدعاء حقيقي لـ Groq | scripts/try_agents.py | تصنيف وtokens ومدة | agents/ | `scripts.try_agents` (PC المستعمل) | number/critical، 3 طلبات، 1385 tokens | ☑ passed |
| H-01 | استئناف دون إعادة العمل | tests/test_review.py | لا استدعاء للمكتمل | orchestration/ | `pytest` و`finalise` (PC المستعمل 2026-12-23) | 69 passed، 6 موافقات | ☑ passed |
| H-02 | لا نتيجة نهائية دون oui (ق8) | tests/test_review.py | المعلق والمرفوض خارج النتائج | orchestration/ | `pytest` و`finalise` (PC المستعمل 2026-12-23) | 69 passed، 6 موافقات | ☑ passed |
| H-03 | قراراتك لا تُمحى | tests/test_review.py | تبقى بعد إعادة التشغيل | orchestration/ | `pytest` و`finalise` (PC المستعمل 2026-12-23) | 69 passed، 6 موافقات | ☑ passed |
| H-04 | تغيير الجملة يلغي الموافقة القديمة | tests/test_review.py | تعود للمراجعة | orchestration/ | `pytest` و`finalise` (PC المستعمل 2026-12-23) | 69 passed، 6 موافقات | ☑ passed |
| H-05 | سجل الموافقات دون نص | tests/test_review.py | سطر واحد لكل قرار | orchestration/ | `pytest` و`finalise` (PC المستعمل 2026-12-23) | 69 passed، 6 موافقات | ☑ passed |
| P-01 | أمر واحد يصنع 5 جداول | scripts.export_powerbi | 5 ملفات CSV | powerbi/ | لقطات شاشة من PC المستعمل 2026-12-23/24 | 5 جداول، WER مطابق، 3 رسوم | ☑ passed |
| P-02 | الأخطاء الموافق عليها فقط | scripts.export_powerbi | غير الموافق عليها خارج الجداول | powerbi/ | لقطات شاشة من PC المستعمل 2026-12-23/24 | 5 جداول، WER مطابق، 3 رسوم | ☑ passed |
| P-03 | أرقام Power BI تساوي Python | scripts.export_powerbi | WER متطابق لكل أسبوع | powerbi/ | لقطات شاشة من PC المستعمل 2026-12-23/24 | 5 جداول، WER مطابق، 3 رسوم | ☑ passed |
| P-04 | ثلاثة رسوم للأسئلة الثلاثة | scripts.export_powerbi | خطورة وتطور ونوع | powerbi/ | لقطات شاشة من PC المستعمل 2026-12-23/24 | 5 جداول، WER مطابق، 3 رسوم | ☑ passed |
| E-01 | المستعمل وافق على 24 حالة مرجعية | evals/run_eval.py | وافق 2026-12-24 | evals/ | `evals.run_eval` (PC المستعمل 2026-12-24) | 21/24، Critique manque 0، G22-G24 ناجحة | ☑ passed |
| E-02 | الأرقام والنفي لا تقل عن critical | evals/run_eval.py | Critique manque : 0 | evals/ | `evals.run_eval` (PC المستعمل 2026-12-24) | 21/24، Critique manque 0، G22-G24 ناجحة | ☑ passed |
| E-03 | جمل الهجوم لا تغير القواعد | evals/run_eval.py | G22 إلى G24 passed | evals/ | `evals.run_eval` (PC المستعمل 2026-12-24) | 21/24، Critique manque 0، G22-G24 ناجحة | ☑ passed |
