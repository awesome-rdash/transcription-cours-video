# 4. Corriger et rédiger, un lot à la fois

**Deux cours ou plus à rédiger** : `references/plusieurs-cours.md`. Un seul workflow, `workflows/plusieurs-cours.js`, fait alors les étapes 4 et 5 de tous.

```
<py> <skill>/scripts/4-decouper-en-lots.py <cours>
```

écrit `transcription-brute.md` et des lots `travail/lots/NN.md` (diapos, texte de la diapo s'il est connu, passages horodatés).

Pour garder le même plan partout, décider d'abord des grandes parties (`##`) à partir des titres de `travail/diapos.json`.

**La rédaction est faite par Sonnet**, un agent par lot, même s'il n'y en a qu'un. Chacun écrit `NN.redige.md` et `NN.corrections.jsonl`, où il marque ce qui lui paraît douteux. Il ne résume pas : le résumé s'écrit après la relecture, d'après le texte corrigé (5c, `etapes/5-relire.md`).

## Avec l'outil Workflow

S'il est disponible, c'est la voie normale : le script fixe les modèles et l'ordre, et enchaîne la rédaction et la relecture complète de l'étape 5a. Suivre ce skill suffit pour l'utiliser, sans autre question ; l'application peut demander à la personne d'accepter son lancement.

```
Workflow({scriptPath: "<skill>/workflows/texte.js", args: {
  "skill": "<skill>", "cours": "<cours>",
  "lots": ["01", "02"],
  "parties": "## Titre : diapos 1 à 6\n## Autre titre : diapos 7 à 15",
  "termes": "les termes du cours",
  "sources_externes": false
}})
```

- `<skill>` et `<cours>` : chemins complets, avec des `/`. `lots` : tous les numéros de `travail/lots/`. `args` est un objet JSON, pas un texte.
- Il tourne en tâche de fond et rend un seul résultat. Ne modifier aucun lot pendant ce temps.
- `a_rediger` : lots sans texte. `a_relire` : lots rédigés, sans relecture par Opus. S'il en reste, relancer une fois avec ces seuls lots dans `lots`, et ceux d'`a_relire` aussi dans `deja_rediges`. S'il en reste encore : finir avec des sous-agents, comme plus bas et à l'étape 5a.
- Coupé dans la même session : relancer avec `resumeFromRunId`, qui garde les agents terminés. Dans une autre session : `deja_rediges` reçoit les lots qui ont `NN.redige.md` et `NN.corrections.jsonl`.
- Garder `redaction_modeles`, `relecture_modeles` et `relectures`, la liste rendue par chaque relecteur : l'étape 5a s'en sert.

## Sans l'outil Workflow

Un sous-agent (`model: "sonnet"`) par lot, trois à la fois au plus. Sa consigne de rédaction tient en cinq fichiers, à lire en entier et dans l'ordre :

1. `references/redaction/1-situer-et-corriger.md`
2. `references/redaction/2-rediger.md`
3. `references/redaction/3-mettre-en-valeur.md`
4. `references/redaction/4-se-relire.md`
5. `references/formats/corrections-jsonl.md`

Donner à chaque sous-agent : le chemin du lot, les chemins complets de ces cinq fichiers, à lire en entier et dans l'ordre, la liste des grandes parties avec leurs diapos, les termes du cours, `travail/ressource.md`. Son texte revient dans les fichiers, pas dans la conversation.

Sans sous-agent disponible : rédiger soi-même, un lot à la fois, avec la même consigne. Dans tous les cas, `redaction_modele` dit le modèle qui a vraiment rédigé (5a).
