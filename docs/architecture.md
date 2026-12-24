# Architecture

```
CSV (référence + texte du modèle)
  → Python : contrôle, normalisation, WER/CER
  → Agent 1 : catégorie  → Agent 2 : gravité et correction
  → Humain : oui / non (data/review/revue.csv)
  → Agent 3 : résumé des chiffres approuvés
  → Export en étoile → Power BI
```

L'export Power BI et le résumé sont deux commandes séparées.

| Dossier | Rôle |
|---|---|
| `tools/` | Lecture du CSV, données personnelles, normalisation, métriques |
| `agents/` | Différences entre mots, appels Groq, règles de gravité |
| `orchestration/` | Reprise après arrêt, fichier de revue, journal |
| `scripts/` | Commandes lancées par l'utilisateur |
| `prompts/library/` | Instructions des agents, versionnées |
| `evals/` | 24 cas de référence |
| `tests/` | Tests sans clé Groq |
| `powerbi/` | Tables, mesures DAX, tableau de bord |

## Choix
- Les calculs sont faits par Python, pas par le modèle.
- Trois appels simples et successifs, sans framework d'agents.
- Fichiers CSV plutôt qu'une base de données : un seul utilisateur, petit volume.
- Pas d'API ni d'interface web dans cette version.
