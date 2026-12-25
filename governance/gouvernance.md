# Gouvernance

Portfolio MVP. Ce document décrit ce qui existe, et ce qui manque.

## Rôles
| Rôle | Qui |
|---|---|
| Propriétaire du projet, relecteur des erreurs, auteur des réponses de référence | elyess1980 |

Une seule personne tient tous les rôles : il n'y a pas de double contrôle.

## Données
| Donnée | Traitement |
|---|---|
| Phrases d'exemple | Inventées |
| Phrase de référence et phrase du modèle | Envoyées à Groq (service externe) pour la classification et la gravité |
| Résumé (agent 3) | Reçoit uniquement des chiffres |
| `data/private/`, `data/output/`, `data/review/` | Exclus de Git |
| `powerbi/data/` | Publié avec le projet ; ne contient pas le texte des phrases |
| Clé Groq | Dans `.env`, exclu de Git |

Avant d'utiliser des données réelles : obtenir un accord écrit, vérifier les conditions de Groq, convenir d'une durée de conservation.

## Conservation
Durée fixée par écrit par l'entreprise ; sans durée fixée, suppression à la remise du rapport. Suppression manuelle : voir `docs/real_data.md`.

## Décision humaine
- Seules les erreurs marquées `oui` sont exportées.
- Chaque nouvelle décision est notée dans `data/output/audit.log` (date, identifiant, décision, gravité), sans texte de phrase.
- Le journal ne note pas le nom du relecteur.

## Changements
- Règles métier : `docs/business_rules.md`
- Décisions et raisons : `docs/decisions.md`
- Instructions des agents, versionnées : `prompts/library/`
- Une nouvelle version des instructions est comparée sur `evals/golden.csv` avant d'être adoptée.

## Ce qui manque
- Procédure en cas d'incident (hors révocation de la clé : la révoquer et la remplacer immédiatement).
- Second relecteur et accord entre relecteurs.
- Contrôle d'accès : l'outil tourne en local, sans comptes.
