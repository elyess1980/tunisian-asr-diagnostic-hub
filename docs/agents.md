# Fiches des agents

Les trois « agents » sont des appels LLM simples, l'un après l'autre. Ils n'ont aucun outil, aucune mémoire et aucun accès aux fichiers : le code Python prépare l'entrée et reçoit la réponse.

## Commun aux trois
| Point | Règle |
|---|---|
| Accès | Aucun : réponse texte uniquement |
| Format | JSON strict, vérifié par Pydantic ; champs inconnus refusés |
| Données non fiables | Les phrases sont placées dans le message de données, jamais dans les instructions |
| Réponse invalide | 2 nouveaux essais, puis erreur |
| Limite par minute | Attente puis nouvel essai (3 attentes au plus, 60 secondes au plus chacune) |
| Autre panne ou quota du jour | Modèle de secours ; si le quota est épuisé sur les deux, arrêt puis reprise plus tard |
| Clé refusée | Arrêt immédiat |

## Agent 1 : classification
| Point | Contenu |
|---|---|
| Rôle | Donner une catégorie à chaque différence |
| Entrée | Phrase de référence, phrase du modèle, liste des différences calculée par Python |
| Sortie | `index`, `category` (number, negation, name, french, spelling, local, other) |
| Interdit par le code | Catégorie hors liste ; oublier ou ajouter une différence ; décider contre les règles chiffres, négation ما…ش et noms connus |
| Validation humaine | Oui, dans le fichier de revue |
| Évaluation | 24 cas : catégorie correcte 21/24 |
| Instructions | `prompts/library/classify_v2.txt` |

## Agent 2 : gravité et correction
| Point | Contenu |
|---|---|
| Rôle | Proposer une gravité et un type de correction |
| Entrée | Comme l'agent 1, avec les catégories |
| Sortie | `index`, `severity` (minor, medium, important, critical), `correction` (dictionary, training_data, writing_rule) |
| Interdit par le code | Sortir des limites de gravité de la catégorie |
| Validation humaine | Oui ; le relecteur peut changer la gravité |
| Évaluation | 24 cas : gravité correcte 22/24, aucune erreur critique manquée. Le type de correction n'est pas évalué |
| Instructions | `prompts/library/severity_v1.txt` |

## Agent 3 : résumé
| Point | Contenu |
|---|---|
| Rôle | Résumer en français et en anglais |
| Entrée | Chiffres issus des erreurs approuvées, sans le texte des phrases |
| Sortie | `summary_fr`, `summary_en` |
| Interdit par le code | Écrire un nombre en chiffres absent des données |
| Validation humaine | Aucune étape prévue : relire avant de partager |
| Évaluation | Aucune évaluation de la qualité |
| Instructions | `prompts/library/summary_v3.txt` |

Le code indique à l'agent si les données sont simulées (fichiers d'exemple) ou non. Le respect de cette consigne par le modèle n'a pas été vérifié avec un appel réel.
