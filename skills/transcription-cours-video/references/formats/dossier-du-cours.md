# Fichiers produits

Dans le dossier de travail ; `livrer` copie `texte-redige.md`, `images/`, `resume.md` et le PDF, sous son nom lisible, dans `<dossier final>/<cours>/`.

```
<cours>/
  document.pdf             seulement si demandé : page de garde, fiche technique, sommaire, résumé, texte, corrections et décisions, notice
  texte-redige.md          texte rédigé, avec les images
  resume.md                liste à puces par partie
  corrections.md           corrections, incertitudes, écarts avec la ressource, décisions
  fiche-technique.json     versions, dates, modèles et relectures, pour un autre programme (`references/formats/fiche-technique-json.md`)
  pivot.json               tout le cours en un fichier, écrit à l'assemblage, pour un site ou un autre programme (`references/formats/pivot-json.md`)
  transcription-brute.md   sortie de la reconnaissance vocale, jamais modifiée
  images/                  012_00-35-10_titre-court.png
  travail/                 données des scripts : reprise, lots, informations de la page de garde
```

Un cours recomposé à partir de plusieurs vidéos (`references/repartir-les-cours.md`) a le même contenu, dans `<dossier de travail>/cours-recomposes/<cours>/`. Les dossiers des vidéos d'origine restent, avec leur transcription et leur audio complets, sans texte rédigé.
