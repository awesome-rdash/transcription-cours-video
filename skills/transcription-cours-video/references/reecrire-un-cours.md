# Réécrire un cours déjà relu

Pour un nouveau style ou de nouvelles consignes, sans refaire la transcription. L'ancien dossier reste intact.

1. **Reporter** d'abord ce qui attend dans la page d'écoute : `2c-ecouter-cours.py reprendre <cours>`.
2. **Copier** tout le dossier du cours en `<cours>-v2`, à côté. Dans la copie seulement :
   - supprimer `travail/ecoute.json`, `travail/sources-consultees.json`, `pivot.json` et les `NN.resume.md` : la recherche dans les sources et le résumé se refont au point 5, d'après le nouveau texte ;
   - `0-suivre-cours.py completer <cours>-v2` avec `{"relecture_humaine": null, "relecture_modele": null, "resume_modele": null, "exports": {"dossier": null, "livraisons": []}}`.
3. **Réécrire** `NN.redige.md`, avec les sous-agents de « Rédiger », dans `references/travailler-sans-workflow.md`, et non `workflows/2-rediger-lots.js`, qui ne connaît ni l'ancien texte ni le point 4, d'après le lot, la consigne de rédaction (les six fichiers listés au même endroit) **et l'ancien `NN.redige.md`** : là où la personne a corrigé, ses mots l'emportent sur la transcription. Garder `NN.corrections.jsonl` : y ajouter des lignes, n'en retirer ni n'en modifier aucune.
4. **Relire les `decision`** de chaque `NN.corrections.jsonl`, une par une : chacune est-elle encore respectée dans le texte ? « Garder l'oral » interdit de reformuler le passage.
5. Reprendre à `etapes/2b-mener-la-relecture.md`, relecture complète par Opus et résumé compris. Donner aussi au relecteur la liste des passages corrigés par la personne (`reportes`, et ses notes déjà intégrées, `notes_reprises`, dans `travail/ecoute.json` de l'ancien dossier) : sa consigne lui interdit d'y toucher.
6. Dire à la personne que la version 2 n'a plus de relecture humaine, et que la liste des cours faits suit toujours l'ancien dossier. Son export remplace celui de l'ancien, dans le même dossier : lui demander d'abord si elle veut en garder une copie ailleurs. Une livraison, elle, refuse d'écraser l'ancienne : demander un autre dossier final, ou si elle veut la retirer elle-même.
