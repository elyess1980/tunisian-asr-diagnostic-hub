# CHECKLIST
الحالة NOT VERIFIED حتى نرى دليل النجاح.

| ID | المتطلب | طريقة الاختبار | النتيجة المتوقعة | الملف | الدليل | النتيجة الملاحظة | الحالة |
|---|---|---|---|---|---|---|---|
| R-ق1 | ق1: الأرقام والمبالغ: حرج | إدخال: خمسين ← خمسة؛ وحالة: خمسين = 50 ليس خطأ | حرج | tests/ | `pytest` + GitHub Actions CI #1، G01–G03 | ناجحة | ☑ passed |
| R-ق2 | ق2: النفي: حرج | إدخال: ما نحبش ← نحب؛ وحالة: ما نحبش = مانحبش ليس خطأ | حرج | tests/ | `pytest` + GitHub Actions CI #1، G04–G05 | ناجحة (صيغة ما…ش؛ موش تعتمد على النموذج) | ☑ passed |
| R-ق3 | ق3: أسماء المدن والمؤسسات: مهم | إدخال: صفاقس ← صفاء؛ وحالة: STEG = الستاغ ليس خطأ | مهم | tests/ | `evals.run_eval` G06–G09 | ناجحة | ☑ passed |
| R-ق4 | ق4: الكلمات الفرنسية: بسيط أو متوسط | إدخال: facture ← فاكتور؛ وحالة: ضاعت الكلمة أو تغير معناها: متوسط | بسيط | tests/ | `evals.run_eval` G10–G12 | G12 فشلت | ◐ جزئي |
| R-ق5 | ق5: الإملاء المعتمد برشا | إدخال: برشا ← برشة؛ وحالة: برشا ← برشت: متوسط | بسيط | tests/ | `evals.run_eval` G13–G15 | G14 فشلت | ◐ جزئي |
| R-ق6 | ق6: الكلمات المحلية | إدخال: ياسر ← برشا؛ وحالة: ضاعت أو تغير معناها: مهم | متوسط | tests/ | `evals.run_eval` G16–G17 | G17 فشلت | ◐ جزئي |
| R-ق7 | ق7: عدة أخطاء: أعلى درجة | إدخال: خطأ رقم وخطأ إملاء؛ وحالة: درجتان متساويتان: نفس الدرجة | حرج | tests/ | `pytest` test_sentence_takes_highest_severity (بيئة Claude 2026-12-25) | 84 passed | ☑ passed |
| R-ق8 | ق8: لا نتيجة نهائية دون موافقة المستعمل | إدخال: human_validated فارغ؛ وحالة: حكم مرفوض: لا يظهر | لا تظهر في النتائج النهائية | tests/ | `pytest` + GitHub Actions CI #1 tests/test_review.py | المعلق والمرفوض لا يظهر | ☑ passed |
| R-ق9 | ق9: Python يحسب WER وCER والأرقام | إدخال: نفس الملف مرتين؛ وحالة: جملة ناتجة فارغة | نفس الأرقام | tests/ | `pytest` + GitHub Actions CI #1 tests/test_metrics.py | ناجحة؛ تشغيل نفس الملف مرتين لم يختبر | ◐ جزئي |
| R-ق10 | ق10: فشل Groq: الحالة error | إدخال: انقطاع الاتصال؛ وحالة: نفاد الحد اليومي: يتوقف التشغيل | error وليس passed | tests/ | `pytest` + GitHub Actions CI #1 tests/test_agents.py | الحد اليومي والرد غير الصالح ناجحان؛ انقطاع الاتصال لم يختبر | ◐ جزئي |
| S-01 | المفتاح خارج Git والسجلات | البحث في الملفات وتاريخ Git | لا سر ظاهر | .gitignore | `scan_secrets` + CI | لا مفتاح؛ .env خارج المستودع | ☑ passed |
| S-02 | مقاومة prompt injection من CSV | جملة تحوي تعليمات | تعامل كبيانات | agents/ | `pytest` + GitHub Actions CI #1، G22–G24 | ناجحة (عينة صغيرة) | ☑ passed |
| S-03 | رفض بيانات تشبه رقم هاتف | صف تجريبي برقم مختلق | يُرفض أو يُخفى | tools/ | `py -m uv run pytest -q` (PC المستعمل 2026-12-23) | 33 passed، يُرفض | ☑ passed |
| S-04 | التحقق من رد النموذج | رد غير صالح | محاولات محدودة ثم error | agents/ | `pytest` + GitHub Actions CI #1 test_two_retries_then_error | 3 طلبات ثم error | ☑ passed |
| S-05 | سجل الموافقات | الموافقة على حكم | سطر بالتاريخ | orchestration/ | `pytest` + GitHub Actions CI #1 test_audit_logs_once_without_text | سطر واحد دون نص | ☑ passed |
| S-06 | فحص ثغرات المكتبات | أداة فحص قبل النشر | لا ثغرة حرجة معروفة | pyproject.toml | `py -m uv run pip-audit` (PC المستعمل 2026-12-23) | No known vulnerabilities | ☑ passed |
| S-07 | أخطاء دون تفاصيل داخلية | إدخال ملف فاسد | رسالة واضحة دون stack trace | scripts/ | `pytest` tests/test_csv_loader.py + CI | رسالة واضحة دون نص الجملة (أخطاء CSV) | ☑ passed |
| O-01 | انتظار 429 والاستئناف | محاكاة 429 | استئناف دون تكرار | orchestration/ | `pytest` + GitHub Actions CI #1 (محاكاة) | انتظار ثم استئناف دون تكرار | ☑ passed |
| O-02 | البديل عند تعذر النموذج الأساسي | محاكاة فشل | استعمال البديل مرة محدودة | orchestration/ | `pytest` + GitHub Actions CI #1 test_fallback_model (محاكاة) | البديل يعمل؛ لم يختبر باستدعاء حقيقي | ☑ passed |
| O-03 | قياس tokens وP95 | تشغيل تجريبي | تقرير | orchestration/ | `scripts.analyse` (PC المستعمل) | 18 طلباً، 7791 token، P95 1.3s | ☑ passed |
| O-04 | Golden dataset (24 حالة على الأقل) | عد الحالات وأنواعها | عادية وغامضة وحدية وعدائية | evals/ | evals/golden.csv | 24 حالة وافق عليها المستعمل | ☑ passed |
| O-05 | تحليل الأخطاء | مراجعة الفاشلة | كل عيب مصحح يصير test | evals/ | `evals.run_eval` | 3 حالات ما زالت تفشل | ◐ جزئي |
| O-06 | إصدارات prompts والنماذج والرجوع | الرجوع لنسخة سابقة | تعمل | prompts/library/ | docs/final_audit.md | الإصدارات محفوظة؛ الرجوع لم يُجرَّب | ◐ جزئي |
| O-07 | GitHub Actions دون مفتاح | push تجريبي | الاختبارات الحتمية تنجح | .github/workflows/ | GitHub Actions CI #1 | نجح دون مفتاح (38s) | ☑ passed |
| O-08 | Star Schema وDAX | مقارنة Power BI بـ Python | أرقام متطابقة | powerbi/ | Power BI DAX مقابل Python | متطابق؛ Actualiser لم يختبر | ☑ passed |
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
| S-08 | البيانات الحقيقية لا تُكتب في مجلد منشور | tests/test_paths.py | مخرجاتها داخل data/private؛ مكان آخر يُرفض | scripts/paths.py | `pytest` (بيئة Claude 2026-12-25) | 84 passed | ☑ passed |
| S-09 | الملخص لا يقول إن البيانات الحقيقية مخترعة | tests/test_agents.py | العلامة تُرسل صحيحة للنموذج | agents/pipeline.py | `pytest` (بيئة Claude 2026-12-25) | الإرسال ناجح؛ رد النموذج الحقيقي لم يختبر | ◐ جزئي |
| O-10 | تقييم الوكلاء بعد تغيير التعليمات (ADR-12) | `py -m uv run python -m evals.run_eval` | لا خطأ حرج مفقود | evals/ | لم يُشغَّل بعد تغييرات 2026-12-25 (تعليمات الوكيلين 1 و2 لم تتغير) | - | N/A في CI؛ يدوي |
| O-11 | تكلفة الطلب | tokens المقاسة × السعر | تقدير معلن | docs/final_audit.md | تشغيل 2026-12-23/24 | 0 في الخطة المجانية؛ السعر المدفوع غير مؤكد | ◐ جزئي |
| O-12 | circuit breaker وتأخير متدرج | محاكاة أعطال متكررة | توقف مؤقت | agents/llm.py | - | غير منفذ | ☐ NOT VERIFIED |
