# Tunisian ASR Diagnostic Hub — مختبر تشخيص جودة الصوت التونسي

**[English](#english) | [Français](#français)**

![Power BI dashboard](docs/dashboard.png)

> All data is **invented**. The figures show how the method works. They are **not** a benchmark of any real speech-to-text model.

## English

### Problem
Speech-to-text (ASR) models make costly mistakes on Tunisian Arabic: amounts, negation, city and institution names, French words and local expressions. This project measures, classifies, prioritises and tracks those mistakes.

### How it works
| Step | Who | What |
|---|---|---|
| 1 | Python | Checks the CSV; refuses duplicates, phone numbers and e-mail addresses |
| 2 | Python | Computes WER and CER, raw and corrected for accepted spellings (STEG = الستاغ, 50 = خمسين) |
| 3 | Agent 1 (LLM) | Classifies each error |
| 4 | Agent 2 (LLM) | Proposes severity and correction; Python enforces limits (errors it recognises as numbers or negation are always critical: digits, a fixed list of number words, and ما…ش; other forms such as موش depend on the model) |
| 5 | Human | Approves or rejects each error in a review file |
| 6 | Agent 3 (LLM) | Summarises approved figures only; invented numbers are rejected |
| 7 | Python + Power BI | Exports fact and dimension tables; dashboard with DAX measures |

The agents are simple sequential LLM calls with strict JSON output, without tools or autonomy. No agent framework: it was not needed.

### Evaluation (24 reference cases)
| | Prompt v1 | Prompt v2 |
|---|---|---|
| Cases passed | 20/24 | **21/24** |
| Correct category | 20/24 | 21/24 |
| Correct severity | 22/24 | 22/24 |
| Missed critical errors | 0 | 0 |

The three prompt-injection cases passed. Three cases still fail: a French word in Arabic letters (G12), a spelling variant labelled as a local word (G14) and a local word labelled as "other" (G17). Prompt v2 was improved after looking at this same set, so its score is **optimistic**. Some city names are recognised by a fixed list, not by the model.

### Limits
- Invented sentences; the weekly trend was built for the demonstration.
- Text only, no audio: accent effects cannot be measured.
- One evaluator, who also defined the reference answers.
- People's names and numbers written in words are not detected as personal data.
- The Agent 3 summary has no quality evaluation.

### Install (Windows PowerShell, Python 3.14)
```powershell
py -m pip install --user uv
py -m uv sync
py -m uv run pytest -q
Copy-Item .env.example .env   # then put your own Groq API key in .env
```

### Run
```powershell
py -m uv run python -m scripts.analyse data\history.csv
# Open data\review\revue.csv, fill "decision" with oui (yes) or non (no), save as CSV UTF-8
py -m uv run python -m scripts.finalise data\history.csv
py -m uv run python -m scripts.export_powerbi data\history.csv
```
Power BI: open `powerbi/asr_dashboard.pbix`. The file paths in the queries point to the author's computer: change them to your folder (see `powerbi/power_query.txt`), then click **Refresh**.

Free Groq plans have rate limits: if a run stops, run the same command again; finished sentences are kept.

*Built with the help of an AI assistant.*

## Français

### Problème
Les modèles de reconnaissance vocale (ASR) font des erreurs coûteuses en arabe tunisien : montants, négation, noms de villes et d'institutions, mots français et expressions locales. Ce projet les mesure, les classe, les priorise et les suit dans le temps.

### Fonctionnement
1. **Python** contrôle le fichier CSV et calcule WER et CER (bruts et corrigés).
2. **Deux agents** (LLM) classent chaque erreur puis proposent sa gravité. Python impose les limites : un nombre ou une négation que le code reconnaît (chiffres, liste de nombres en lettres, forme ما…ش) est toujours critique ; les autres formes, comme موش, dépendent du modèle.
3. **Un humain** approuve ou rejette chaque erreur.
4. **Un troisième agent** résume uniquement les chiffres approuvés.
5. Les tables en étoile alimentent un tableau de bord **Power BI**.

### Évaluation
Sur 24 cas de référence : **21 réussis** avec la version 2 des instructions (20 avec la version 1), aucune erreur critique manquée, les trois phrases piégées réussies. Trois cas échouent encore. La version 2 ayant été améliorée sur ce même jeu, la note est **optimiste**.

### Limites
Phrases inventées ; texte sans audio ; un seul évaluateur ; les noms de personnes ne sont pas détectés ; le résumé n'est pas évalué.

### Installation et utilisation
Les commandes sont dans la partie anglaise. Dans le fichier de revue, la décision s'écrit `oui` ou `non`.

*Réalisé avec l'aide d'un assistant IA.*
