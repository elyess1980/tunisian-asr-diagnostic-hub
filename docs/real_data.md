# Utiliser de vraies données

**Avant tout :** accord écrit du propriétaire des données. Le texte des phrases est envoyé à Groq (service externe). Retirez les noms de personnes : l'outil ne les détecte pas.

## Où et sous quel format
- Fichier : `data\private\client.csv` (dossier exclu de Git). Créez le dossier s'il n'existe pas.
- Encodage : CSV UTF-8.
- Colonnes : `clip_id,reference_text,hypothesis_text,period_week,human_validated`
- Gardez **un seul fichier** et ajoutez-y les nouvelles semaines : chaque nom de fichier a ses propres résultats.

## Commandes
```
py -m uv run python -m scripts.analyse data\private\client.csv
py -m uv run python -m scripts.finalise data\private\client.csv
py -m uv run python -m scripts.export_powerbi data\private\client.csv
```
Tous les résultats vont dans `data\private\output\client\`. Le fichier de revue est `revue.csv` dans ce dossier.
Un fichier placé ailleurs est refusé, sauf les deux exemples.

## Power BI
Copiez `powerbi\asr_dashboard.pbix` dans `data\private\`, ouvrez **la copie**, et changez les chemins des requêtes vers `data\private\output\client\powerbi\`.
N'enregistrez jamais de vraies données dans `powerbi\asr_dashboard.pbix` : ce fichier est publié.

## Sauvegarder et vérifier
- Copiez `data\private\` sur un support protégé : Git ne le sauvegarde pas.
- `git status --short` ne doit montrer aucun fichier de `data\private\`.

## Limite pour les exemples
`sample.csv` et `history.csv` partagent le même fichier de revue : relancer l'analyse sur l'un réécrit la revue de l'autre.

## Conservation et suppression
Conserver les données pendant la durée fixée par écrit par l'entreprise ; sans durée fixée, les supprimer à la remise du rapport.

La suppression est manuelle. Pour un fichier `client.csv`, supprimer seulement ce qui concerne ce client :
- `data\private\client.csv`
- le dossier `data\private\output\client\`
- la copie du tableau Power BI dans `data\private\`
- vos sauvegardes et la Corbeille

Cela ne supprime pas ce qui a été envoyé à Groq : vérifiez ses conditions avant d'accepter les données.
