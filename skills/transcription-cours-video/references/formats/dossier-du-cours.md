# Le dossier de travail d'un cours

Ce qui se lit et se donne est ailleurs, dans le dossier d'export (`references/formats/dossier-d-export.md`).

```
<cours>/
  fiche.json               identité, droits, réglages, avancement (`references/formats/fiche-du-cours.md`)
  exports.json             les exports voulus, et où ils sont (`references/formats/exports-json.md`)
  sources/                 ce qui a été récupéré : audio, vidéo, diapos, documents (`references/formats/sources-du-cours.md`)
  images/                  012_00-35-10_titre-court.png : une image par diapo
  travail/                 données de la transcription, de la rédaction et de la relecture
    transcription.json, segments.jsonl     ce que la machine a entendu, et comment ; `mots` : le début de chaque mot
    lots/                                  les lots à rédiger, rédigés, relus (`references/formats/texte-de-travail.md`)
    heures/                                NN.json, l'heure de chaque paragraphe ; NN.a-dater.md, la fiche de l'agent qui la note
    sources-consultees.json                (`references/formats/sources-consultees-json.md`)
    ecoute.json, retours.md                la page d'écoute, et ce qui en est reporté
  transcription-brute.md   sortie de la reconnaissance vocale, jamais modifiée
  pivot.json               tout le cours en un fichier, écrit à l'assemblage ; les exports ne lisent que lui (`references/formats/pivot-json.md`)
  document.html            le PDF à imprimer soi-même, si aucun navigateur n'a pu le faire
  migration.json           seulement dans un cours fait avant ce rangement : ce qui a été déplacé, pour pouvoir l'annuler
```

Un cours recomposé à partir de plusieurs vidéos (`references/repartir-les-cours.md`) a le même contenu, dans `<dossier de travail>/cours-recomposes/<cours>/`. Les dossiers des vidéos d'origine restent, avec leur transcription et leur audio complets, sans texte rédigé.

Un cours de l'ancien rangement a ses informations dans `travail/infos.json`, sans `fiche.json`. Tous les scripts le refusent, sauf la migration : `references/migrer-les-anciens-cours.md`.
