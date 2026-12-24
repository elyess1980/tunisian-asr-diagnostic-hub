# Guardrails (garde-fous)

Les garde-fous sont répartis dans le code.

| Étape | Garde-fou | Fichier |
|---|---|---|
| Entrée | Contrôle du CSV ; refus des identifiants en double, e-mails et numéros de 8 chiffres ou plus | `tools/csv_loader.py`, `tools/schemas.py`, `tools/pii.py` |
| Appel au modèle | Format JSON strict ; essais limités ; arrêt en cas de quota ; les agents n'ont aucun outil | `agents/llm.py` |
| Sortie | Gravité bornée par catégorie ; résumé refusé s'il contient un chiffre absent des données | `agents/pipeline.py` |
| Humain | Validation explicite avant export | `orchestration/review.py`, `scripts/export_powerbi.py` |
| Tableur | Une cellule commençant par `=`, `+`, `-`, `@` est neutralisée dans le fichier de revue | `orchestration/review.py` |
| Secrets | `.env` exclu de Git ; recherche de clés Groq | `.gitignore`, `scripts/scan_secrets.py` |

Tests : `tests/test_security.py`, `tests/test_agents.py`, `tests/test_review.py`.

## Limites
- Les noms de personnes et les numéros écrits en lettres ne sont pas détectés.
- La règle « toujours critique » ne couvre que les chiffres, une liste de nombres en lettres et la négation de forme ما…ش ; موش dépend du modèle.
- Les nombres écrits en lettres dans le résumé ne sont pas contrôlés.
- Les pièges (prompt injection) n'ont été testés que sur 3 cas.
