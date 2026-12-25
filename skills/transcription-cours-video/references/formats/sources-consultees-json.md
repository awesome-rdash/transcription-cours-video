# Les sources consultées : `travail/sources-consultees.json`

Une liste, un objet par source **réellement ouverte** pour vérifier ce cours, qu'elle ait répondu ou non. Écrite par qui vérifie (`<regles>/2b-verifier-dans-des-sources.md`), une fois la recherche finie, jamais avant.

```
[{"titre": "HAS, Titre de la recommandation, 2023", "origine": "liste du sujet", "points_cherches": 4, "points_trouves": 1},
 {"titre": "Référentiel du collège de cardiologie, 2022", "origine": "réglages", "points_cherches": 2, "points_trouves": 0}]
```

- `titre` : écrit comme dans le champ `sources` des corrections (`references/formats/corrections-jsonl.md`). Jamais un chemin de la machine : la liste sort dans les documents.
- `origine` : `document du cours`, `réglages`, `liste du sujet` ou `approuvée par la personne`.
- `points_cherches` : combien de doutes, d'écarts et de termes y ont été cherchés, au moins 1. `points_trouves` : pour combien elle a répondu, qu'elle confirme ou qu'elle contredise ; `0` si elle n'a rien donné.
- Aucune source ouverte, parce qu'il n'y avait rien à chercher : `[]`. Recherche pas faite : pas de fichier, et le PDF écrit alors « non notées pour ce cours ».

`2b-controler-lots.py controler` refuse une liste mal remplie. `2b-assembler-pivot.py` la reprend dans `verification.sources_consultees` (`references/formats/pivot-json.md`). La fiche technique du PDF la montre, avec « rien trouvé » pour une source sans réponse.
