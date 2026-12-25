# 3. Transcrire

Toujours en local. Un service en ligne seulement si l'utilisateur le demande expressément.

Des sous-titres ont été importés à l'étape 1 : `3-transcrire-audio.py lancer <cours>` les prend tels quels, en un instant. Passer ensuite à « Vérifier le contenu ». Sinon, continuer ici.

Choisir dans la ressource et les titres des diapos 20 à 60 termes techniques et noms propres (pas de mots courants, la place est limitée) :

```
<py> <skill>/scripts/3-transcrire-audio.py tester <cours> --langue fr --mots "terme, nom propre, ..."
```

Le modèle est celui choisi à la question 10 de `references/questions.md`. Une carte graphique de 2 Go peut manquer de mémoire pour `large-v3` : le script continue alors sur le processeur, plus lent. `"lots": 1` dans les réglages l'évite, mais ralentit un peu `large-v3-turbo`. Montrer l'extrait, la durée estimée et l'appareil, puis demander le feu vert. Si `large-v3` est trop long, proposer `large-v3-turbo` (`"modele"`, avec `0-suivre-cours.py completer`) avant `lancer` : ensuite, le modèle ne change plus. Lancer en tâche de fond, avec les mêmes options :

```
<py> <skill>/scripts/3-transcrire-audio.py lancer <cours> --langue fr --mots "..."
```

Après une coupure, relancer la même commande : elle repart du dernier passage écrit. Ne pas modifier `travail/segments.jsonl`.

## Vérifier le contenu

Toujours, une fois la transcription finie : le titre affiché peut être celui d'un autre cours, et un cours peut être à cheval sur deux vidéos. Suivre `references/repartir-les-cours.md`. Pour plusieurs vidéos, attendre que toutes celles du même enseignement soient transcrites : un seul workflow, `workflows/repartition.js`, les compare.

`4-decouper-en-lots.py` refuse une vidéo dont le contenu n'a pas été vérifié ici.
