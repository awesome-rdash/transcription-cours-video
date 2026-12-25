# 2a. Transcrire l'audio

Toujours en local. Un service en ligne seulement si l'utilisateur le demande expressément.

Des sous-titres ont été importés (`etapes/1-recuperer-les-sources.md`) : `2a-transcrire-audio.py lancer <cours>` les prend tels quels, en un instant. Passer ensuite à `etapes/2a-repartir-les-videos.md`. Sinon, continuer ici.

Choisir dans la ressource et les titres des diapos 20 à 60 termes techniques et noms propres (pas de mots courants, la place est limitée) :

```
<py> <skill>/scripts/2a-transcrire-audio.py tester <cours> --langue fr --mots "terme, nom propre, ..."
```

Le modèle est celui choisi à la question 10 de `references/questions-de-depart.md`. Une carte graphique de 2 Go peut manquer de mémoire pour `large-v3` : le script continue alors sur le processeur, plus lent. `"lots": 1` dans les réglages l'évite, mais ralentit un peu `large-v3-turbo`. Montrer l'extrait, la durée estimée et l'appareil, puis demander le feu vert. Si `large-v3` est trop long, proposer `large-v3-turbo` (`"modele"`, avec `0-suivre-cours.py completer`) avant `lancer` : ensuite, le modèle ne change plus. Lancer en tâche de fond, avec les mêmes options :

```
<py> <skill>/scripts/2a-transcrire-audio.py lancer <cours> --langue fr --mots "..."
```

Après une coupure, relancer la même commande : elle repart du dernier passage écrit. Ne pas modifier `travail/segments.jsonl`.

Une fois la transcription finie, toujours : `etapes/2a-repartir-les-videos.md`.
