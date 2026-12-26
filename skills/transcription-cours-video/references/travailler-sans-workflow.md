# Travailler sans l'outil Workflow

Lu seulement si l'outil Workflow manque ou est désactivé, ou si un workflow laisse des lots à finir. Une partie par workflow, avec les mêmes consignes. Donner aussi à chaque sous-agent les chemins complets de `<skill>` et de `<regles>` : ses consignes en partent.

## Titrer les diapos (`workflows/1-titrer-diapos.js`)

Le faire soi-même, un cours après l'autre, avec `references/agents-des-workflows/1-titrer-les-diapos.md` pour consigne. Ce qu'elle dit de mettre dans `a_decider` se demande à la personne.

## Repérer les cours (`workflows/2a-repartir-cours.js`)

Un sous-agent (`model: "opus"`) par groupe, avec `<regles>/2a-reperer-les-cours.md` pour consigne et la liste des dossiers. Lui donner aussi `<py>`.

## Rédiger (`workflows/2-rediger-lots.js`)

Un sous-agent (`model: "sonnet"`) par lot, trois à la fois au plus. Sa consigne de rédaction tient en six fichiers, à lire en entier et dans l'ordre :

1. `<regles>/2a-rediger-1-situer.md`
2. `<regles>/2a-rediger-2-ecrire.md`
3. `<regles>/2a-rediger-3-mettre-en-valeur.md`
4. `<regles>/2a-rediger-4-se-relire.md`
5. `references/formats/texte-de-travail.md`
6. `references/formats/corrections-jsonl.md`

Donner à chaque sous-agent : le chemin du lot, les chemins complets de ces six fichiers, à lire en entier et dans l'ordre, la liste des grandes parties avec leurs diapos, les termes du cours, `sources/ressource.md`. Son texte revient dans les fichiers, pas dans la conversation.

Sans sous-agent disponible : rédiger soi-même, un lot à la fois, avec la même consigne. Dans tous les cas, `redaction_modele` dit le modèle qui a vraiment rédigé (« Relire et corriger », `etapes/2b-mener-la-relecture.md`).

## Relire le texte (`workflows/2-rediger-lots.js`)

Un sous-agent Opus (`model: "opus"`) qui n'a pas rédigé, un pour trois lots au plus. Lui donner les chemins de `NN.md`, `NN.redige.md`, `NN.corrections.jsonl`, des images, de `sources/ressource.md`, de `<regles>/2a-rediger-1-situer.md`, de `<regles>/2a-rediger-2-ecrire.md`, de `<regles>/2a-rediger-3-mettre-en-valeur.md`, de `<regles>/2a-rediger-4-se-relire.md`, de `references/formats/texte-de-travail.md`, de `references/formats/corrections-jsonl.md` et de `<regles>/2b-relire-le-texte.md`, qui est sa consigne.

Lui dire aussi si les sources externes sont activées (niveau 3, `etapes/2b-mener-la-relecture.md`) : une partie de sa consigne en dépend.

Il corrige lui-même les fautes de rédaction, ajoute les doutes et les écarts dans `NN.corrections.jsonl`, et rend la liste de ce qu'il a fait. Il ne tranche rien : un doute de fond attend la personne (`etapes/2c-trancher-les-points.md`). Après son passage, relancer `2b-controler-lots.py controler`.

Sans Opus disponible, ou sans sous-agent qui n'a pas rédigé : écrire `"relecture_modele": "aucune"`, le dire dans le bilan, et vérifier au moins les dix passages au hasard de `2b-controler-lots.py echantillon <cours>`.

## Résumer (`workflows/2b-resumer-lots.js`)

Deux sous-agents (`model: "opus"`) :

1. **Écrire.** Lui donner les chemins de `NN.redige.md`, de `NN.corrections.jsonl` et de `<regles>/2b-ecrire-le-resume.md`, qui est sa consigne. Rien d'autre : ni le lot, ni les diapos. Il écrit `NN.resume.md`.
2. **Relire**, par un sous-agent qui n'a pas écrit le résumé. Lui donner les chemins de `NN.redige.md`, `NN.resume.md`, `NN.corrections.jsonl`, de `<regles>/2b-ecrire-le-resume.md` et de `<regles>/2b-relire-le-resume.md`, qui est sa consigne. Il corrige le résumé là où il s'écarte du texte, et rend la liste de ses corrections.

Sans Opus disponible : un sous-agent Sonnet écrit le résumé, un autre sous-agent, qui ne l'a pas écrit, le relit, avec les mêmes consignes. Sans sous-agent du tout : l'écrire, puis comparer soi-même chaque puce au texte, et dire dans le bilan que le résumé n'a pas eu de relecteur distinct.

## Dater (`workflows/2b-dater-paragraphes.js`)

Un sous-agent (`model: "sonnet"`) pour trois lots au plus, avec `references/agents-des-workflows/2b-dater-les-paragraphes.md` pour consigne. Lui donner `<py>`, le dossier du cours et ses lots. Sans sous-agent : le faire soi-même, un lot après l'autre.

## Plusieurs cours (`workflows/2-produire-texte-du-cours.js`)

Un cours après l'autre, selon `etapes/2a-rediger-les-lots.md` et `etapes/2b-mener-la-relecture.md`.

## Reprendre les cours écoutés (`workflows/2c-reprendre-cours.js`)

« Intégrer ses retours » et « Contrôler » (`etapes/2c-trancher-les-points.md`), un cours après l'autre.

## Exporter (`workflows/3-exporter-cours.js`)

`etapes/3-exporter-le-cours.md`, un cours après l'autre.
