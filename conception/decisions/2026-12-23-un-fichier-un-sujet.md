# Un fichier, un sujet (23 décembre 2026)

Version 0.2.0. Refonte de l'organisation, sans changement voulu du comportement des scripts.

## Pourquoi

Le skill avait grossi par ajouts. `SKILL.md` (368 lignes), `commun.py`, `redaction.py`, `mise_en_page.py` et trois scripts numérotés de 350 à 420 lignes mêlaient chacun plusieurs sujets. Modifier un point obligeait à relire un gros fichier, et rien ne disait où ranger une nouveauté.

## Ce qui a été décidé

- **Scripts en dossiers par domaine** (`socle`, `cours`, puis un dossier par étape), les scripts numérotés ne gardant que leur aide, leurs arguments et les appels. Leurs noms et leurs options n'ont pas changé.
- **`SKILL.md` en sommaire**, avec un fichier par étape dans `etapes/` et les sujets annexes dans `references/`.
- **Règles écrites et vérifiées** : `conception/architecture.md`, et `tests/test_depot.py` qui refuse un fichier trop long, un nom fourre-tout, une dépendance à contresens, un chemin cité qui n'existe pas.

## Ce qui change pour l'agent de génération

Le texte des consignes a été déplacé, pas reformulé. Cinq choses sont nouvelles :

- **« Règles jamais négociables »** dans `SKILL.md`. Avec un sommaire, un agent peut sauter une étape faute d'avoir lu son fichier ; c'était déjà arrivé pour la relecture par Opus. Chaque règle renvoie au fichier où elle est écrite en entier, et les refus des scripts restent (`scripts/cours/verrous.py`).
- **La consigne de rédaction est un dossier**, `references/redaction/`, plus `references/formats/corrections-jsonl.md`. Le sous-agent qui rédige reçoit les six chemins, à lire dans l'ordre.
- **La consigne du relecteur Opus est un fichier**, `references/relecture-complete.md`, qu'on lui donne tel quel. L'étape 5 demande de lui dire si les sources externes sont activées, car une partie de sa consigne en dépend.
- **« Les faire dans l'ordre, sans en sauter aucune »**, sous le tableau des étapes : seul un fichier d'étape peut dire qu'une étape est inutile ou facultative.
- **Des renvois là où l'ancien fichier unique suffisait** : l'étape 6 cite les sources externes, le signe du doute dans le résumé et le format des corrections ; l'étape 8 cite le dossier créé par `livrer`. Une relecture indépendante a montré qu'un agent qui reprend à l'étape 6 dans une nouvelle session ne les atteignait plus.

## Ce qui a été écarté

- Renommer les scripts à deux verbes (`5-controler-et-assembler.py`, `6-ecouter-et-corriger.py`) : ce sont les commandes connues des consignes et de la documentation.
- Réunir `secondes` (étape 1) et `en_secondes` (étape 3) : proches, pas identiques.
- Découper les deux feuilles de style : une feuille par page, un seul lecteur chacune.

## Vérifié

Le corps de chaque fonction a été comparé avant et après. Sur un cours d'essai, les sorties de `4-decouper-en-lots.py`, `5-controler-et-assembler.py`, `6-trancher-doutes.py`, les données de la page d'écoute, la page HTML du PDF et la livraison sont identiques à l'octet, hors numéro de version et un commentaire de la feuille de style.

Reste à faire avant de publier : une transcription réelle de bout en bout, sur une vidéo courte, par un agent de génération qui suit le nouveau `SKILL.md`.
