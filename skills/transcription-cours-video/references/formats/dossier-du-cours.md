# Le dossier de travail d'un cours

Ce qui se lit et se donne est ailleurs, dans le dossier d'export (`references/formats/dossier-d-export.md`).

```
<cours>/
  pivot.json               tout le cours en un fichier, écrit à l'assemblage ; les exports ne lisent que lui (`references/formats/pivot-json.md`)
  exports.json             les exports voulus, et où ils sont (`references/formats/exports-json.md`)
  transcription-brute.md   sortie de la reconnaissance vocale, jamais modifiée
  document.html            le PDF à imprimer soi-même, si aucun navigateur n'a pu le faire
  images/                  012_00-35-10_titre-court.png
  travail/                 données des scripts : reprise, lots rédigés, informations du cours, sources consultées
```

Un cours recomposé à partir de plusieurs vidéos (`references/repartir-les-cours.md`) a le même contenu, dans `<dossier de travail>/cours-recomposes/<cours>/`. Les dossiers des vidéos d'origine restent, avec leur transcription et leur audio complets, sans texte rédigé.
