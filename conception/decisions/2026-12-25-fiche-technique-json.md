# La fiche technique en JSON (25 décembre 2026)

Version 0.10.0.

**Remplacé le même jour** pour le fichier : `pivot.json` le contient, et « Données du cours » le donne aux autres programmes (`2026-12-25-dossier-d-export.md`). Un cours seulement transcrit n'a donc plus de fichier pour un autre programme avant son premier assemblage. La partie sur les personnes reste vraie.

## Pourquoi

La personne veut afficher sur un site les informations techniques de chaque cours : version, dates, modèles. Elles étaient réparties entre `travail/infos.json`, `travail/transcription.json` et les lots, et la version de l'outil n'était écrite que dans le PDF.

## Ce qui a été décidé

- **Un fichier `fiche-technique.json` à la racine du cours**, écrit dès la fin de la transcription, puis par `assembler` ; `completer` le tient à jour. Un cours seulement transcrit a donc ses métadonnées. Pour cela, la question 8 demande les informations du cours même sans PDF. C'est un résultat recalculé à chaque assemblage, pas une nouvelle source.
- **Deux versions de l'outil** : celle qui a transcrit (`version_outil`, notée dans `travail/transcription.json`) et celle du dernier assemblage. Des mois peuvent les séparer.
- **Les champs sont choisis un par un**, car le fichier est fait pour être publié : ni `accord`, ni chemin de la machine.
- **Un cours recomposé a sa fiche dès sa recomposition** (0.11.0), avec ses vidéos d'origine ; la fiche d'une vidéo répartie dit dans quels cours, pour qu'un site ne montre pas les deux.
- **`livrer` ne le copie pas** : il est demandé dans le dossier de travail.

## Ce qui reste ouvert

- Les 47 cours déjà rédigés ont reçu leur fiche le jour même, par un script à usage unique : date du texte, version lue dans le PDF (2 cours), absente ailleurs. Aucun n'a `version_outil`.

## Les personnes : des listes, avec un statut

`intervenant` était un texte où titre et nom se mélangeaient (« Dr Anne Martin »), pour une seule personne. Un cours a parfois un médecin et une infirmière, et un remplaçant parle sur les diapos d'un autre.

- **`intervenants` et `auteurs_support` sont des listes de `{"nom", "statut"}`.** Le statut est un texte libre, repris tel quel, jamais deviné.
- **Un seul endroit les lit** : `cours/personnes.py`. Il accepte encore l'ancien `intervenant` et les listes de noms simples ; les cours déjà faits ne sont pas à convertir.

## Relever les intervenants sans les demander

Sur 47 cours rédigés, 44 n'avaient pas d'intervenant : il n'était demandé que pour la page de garde d'un PDF, alors que le support affichait le nom dans 43 cas.

- **Un seul point, à l'étape 5a** : l'agent y a déjà les diapos et la transcription. Une première version le faisait aussi à l'étape 2, avec un cas par ligne : trop lourd pour ce que c'est.
- **Un nom seulement entendu ne s'écrit pas** : la reconnaissance vocale l'écorche. Il est donné dans le bilan.
- La version longue a été essayée avec un agent, pas celle-ci.
