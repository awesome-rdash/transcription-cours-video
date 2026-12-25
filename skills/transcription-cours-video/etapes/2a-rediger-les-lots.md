# 2a. Corriger et rédiger, un lot à la fois

**Deux cours ou plus à rédiger** : `references/plusieurs-cours.md`. Un seul workflow, `workflows/2-produire-texte-du-cours.js`, fait alors, pour tous, cette étape et `etapes/2b-mener-la-relecture.md`.

```
<py> <skill>/scripts/2a-decouper-lots.py <cours>
```

écrit `transcription-brute.md` et des lots `travail/lots/NN.md` (diapos, texte de la diapo s'il est connu, passages horodatés).

Pour garder le même plan partout, décider d'abord des grandes parties (`##`) à partir des titres de `sources/diapos.json`.

**La rédaction est faite par Sonnet**, un agent par lot, même s'il n'y en a qu'un. Chacun écrit `NN.redige.md` et `NN.corrections.jsonl`, où il marque ce qui lui paraît douteux. Il ne résume pas : le résumé s'écrit après la relecture, d'après le texte corrigé (« Résumer », `etapes/2b-mener-la-relecture.md`).

## Avec l'outil Workflow

S'il est disponible, c'est la voie normale : le script fixe les modèles et l'ordre, et enchaîne la rédaction et la relecture complète (« Relire et corriger », `etapes/2b-mener-la-relecture.md`). Suivre ce skill suffit pour l'utiliser, sans autre question ; l'application peut demander à la personne d'accepter son lancement.

```
Workflow({scriptPath: "<skill>/workflows/2-rediger-lots.js", args: {
  "skill": "<skill>", "regles": "<regles>", "cours": "<cours>",
  "lots": ["01", "02"],
  "parties": "## Titre : diapos 1 à 6\n## Autre titre : diapos 7 à 15",
  "termes": "les termes du cours",
  "niveau": 3
}})
```

- `<skill>`, `<regles>` et `<cours>` : chemins complets, avec des `/`. `lots` : tous les numéros de `travail/lots/`. `args` est un objet JSON, pas un texte.
- `niveau` : celui du cours, qu'affiche `0-suivre-cours.py montrer <cours>`. Il dit au relecteur si les sources externes sont activées.
- Il tourne en tâche de fond et rend un seul résultat. Ne modifier aucun lot pendant ce temps.
- `a_rediger` : lots sans texte. `a_relire` : lots rédigés, sans relecture par Opus. S'il en reste, relancer une fois avec ces seuls lots dans `lots`, et ceux d'`a_relire` aussi dans `deja_rediges`. S'il en reste encore : finir avec des sous-agents, selon `references/travailler-sans-workflow.md`.
- Coupé dans la même session : relancer avec `resumeFromRunId`, qui garde les agents terminés. Dans une autre session : `deja_rediges` reçoit les lots qui ont `NN.redige.md` et `NN.corrections.jsonl`.
- Garder `redaction_modeles`, `relecture_modeles` et `relectures`, la liste rendue par chaque relecteur : `etapes/2b-mener-la-relecture.md` s'en sert.

## Sans l'outil Workflow

Suivre « Rédiger » dans `references/travailler-sans-workflow.md`.
