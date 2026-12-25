# 1. Extraire les diapos

Une image par diapo :

- horodatages fournis par la plateforme : `1-extraire-diapos.py horodatages <cours> [vidéo]`, liste `[{"t", "titre", "texte"}]` sur l'entrée standard ;
- sinon : `1-extraire-diapos.py detecter <cours> <vidéo>`. Trop ou trop peu de diapos : relancer avec un autre `--seuil` (plus bas, plus de diapos).

## Titres et support

À finir avant la rédaction (`etapes/2a-rediger-les-lots.md`), car les numéros des diapos sont ensuite figés. Un cours, ou plusieurs à la fois :

```
Workflow({scriptPath: "<skill>/workflows/1-titrer-diapos.js", args: {
  "skill": "<skill>", "py": "<py>",
  "cours": [{"dossier": "<cours>", "supports": ["<support projeté>"]}, {"dossier": "<autre cours>", "supports": []}]
}})
```

- Chemins complets, avec des `/`. `args` est un objet JSON, pas un texte. Il tourne en tâche de fond. Sans l'outil Workflow : `references/travailler-sans-workflow.md`.
- `supports` : le support **projeté** du cours, dont les pages remplacent les captures. Vide s'il n'y en a pas, et pour une vidéo au titre suspect (`etapes/0-preparer-le-cours.md`) : ses titres se donnent maintenant, mais le support attend la répartition (`etapes/2a-repartir-les-videos.md`). Il se pose alors sur le cours recomposé, et c'est celui du vrai cours.
- `echecs` : relancer une fois avec ces seuls cours.
- `titres`, cours par cours :
  - `titrees` plus petit que `diapos` : donner les titres manquants, par `1-extraire-diapos.py titrer <cours>` ;
  - `a_decider` : montrer les deux images à la personne, puis `1-analyser-support.py page` ou `capture`, suivi de `<cours>` et des numéros ;
  - `signaler` : le redire dans le bilan. Le nombre de diapos paraît faux : relancer `detecter` avec un autre `--seuil`, puis ce workflow.

**Un support reçu plus tard** se pose de même, sans refaire la rédaction : seules les images changent. Relancer ensuite `2b-assembler-pivot.py`, puis `etapes/3-exporter-le-cours.md` si le cours est déjà exporté.

## Sans diapos

Pour une démonstration filmée, garder les images qui montrent un geste, un schéma ou un matériel. Si l'image n'apporte rien (intervenant face caméra), sauter cette étape ; le texte est alors découpé toutes les dix minutes.
