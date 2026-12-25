# Audit final (2026-12-25)

## Niveau
**Prototype de portfolio.** L'échelle du projet ne permet de déclarer que READY FOR DEVELOPMENT (règles, architecture et plan approuvés). Le code fonctionne sur des exemples, mais READY FOR CONTROLLED PRODUCTION n'est pas atteint, ni READY FOR COMMERCIAL RELEASE.

## Vérifié
| Sujet | Preuve |
|---|---|
| Tests sans clé | 86 passed sur le PC de l'auteur ; GitHub Actions vert jusqu'au commit 045ba2b |
| Analyse réelle avec Groq | 20 phrases, 18 appels, 7791 tokens, P95 1,3 s |
| Évaluation | 21/24, aucune erreur critique manquée (classification v2, gravité v1) |
| Validation humaine | 16 erreurs approuvées, journal des décisions |
| Power BI | WER par semaine identique à Python |
| Résumé (instructions v3) | un essai réel relu |

## Partiel
- 3 cas d'évaluation échouent (G12, G14, G17) ; le jeu a servi à améliorer les instructions.
- Données réelles : dossier séparé testé sans Groq ; parcours complet non exécuté.
- Retour à une ancienne version des instructions : fichiers conservés, retour non essayé. Procédure : changer le nom dans `agents/pipeline.py`, puis relancer les tests et l'évaluation.
- Résumé : pas d'évaluation de qualité.

## Non fait
- Pas de disjoncteur (arrêt temporaire après des pannes répétées) ni de délai progressif avec variation aléatoire.
- Évaluation non automatisée dans GitHub (ADR-12).
- Bouton Actualiser de Power BI avec de nouvelles données : non essayé.
- Installation par une personne non développeuse : non essayée.

## Ce qui empêche la vente
- Installation par un tiers non testée.
- Licences des bibliothèques et du modèle, et conditions de Groq, non vérifiées pour un usage commercial.
- Ni support, ni sauvegarde et restauration testées.
- Conditions de service et confidentialité à confirmer par un professionnel.
- Tableau de bord : le titre indique des données simulées ; l'adapter dans la copie privée.

## Coût par appel au modèle (estimation)
- Offre gratuite utilisée : 0.
- Moyenne observée : environ 310 à 430 tokens par appel.
- En payant : environ 0,00005 à 0,0003 USD par appel pour le modèle principal. Les sources consultées le 2026-12-25 se contredisent (0,15 à 0,33 USD par million de tokens en entrée, 0,60 à 0,75 en sortie) et la page officielle n'a pas confirmé le prix actuel. À vérifier avant tout devis.
