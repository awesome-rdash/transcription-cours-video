# 4. Corriger et rédiger, un lot à la fois

```
<py> <skill>/scripts/4-decouper-en-lots.py <cours>
```

écrit `transcription-brute.md` et des lots `travail/lots/NN.md` (diapos, texte de la diapo s'il est connu, passages horodatés).

**La rédaction est faite par Sonnet** : un sous-agent (`model: "sonnet"`) par lot, même s'il n'y en a qu'un, trois à la fois au plus. Chacun écrit `NN.redige.md` et `NN.corrections.jsonl`, où il marque ce qui lui paraît douteux. Il ne résume pas : le résumé s'écrit après la relecture, d'après le texte corrigé (5c, `etapes/5-relire.md`).

Sa consigne de rédaction tient en cinq fichiers, à lire en entier et dans l'ordre :

1. `references/redaction/1-situer-et-corriger.md`
2. `references/redaction/2-rediger.md`
3. `references/redaction/3-mettre-en-valeur.md`
4. `references/redaction/4-se-relire.md`
5. `references/formats/corrections-jsonl.md`

Pour garder le même plan partout, décider d'abord des grandes parties (`##`) à partir des titres de `travail/diapos.json`. Donner à chaque sous-agent : le chemin du lot, les chemins complets de ces cinq fichiers, à lire en entier et dans l'ordre, la liste des grandes parties avec leurs diapos, les termes du cours, `travail/ressource.md`. Son texte revient dans les fichiers, pas dans la conversation.

Sans sous-agent disponible : rédiger soi-même, un lot à la fois, avec la même consigne. Dans tous les cas, `redaction_modele` dit le modèle qui a vraiment rédigé (5a).
