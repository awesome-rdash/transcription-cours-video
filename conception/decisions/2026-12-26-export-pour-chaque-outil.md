# Un fichier d'export pour chaque outil (26 décembre 2026)

## Pourquoi

Le site et le générateur de cartes exécutaient le code d'un autre outil, ou n'avaient rien de prévu. La personne ne lit que le PDF transcrit et le site : personne n'ouvrait les quatre Markdown exportés.

## Ce qui a été décidé

- **Un fichier par lecteur** : « Données du cours » pour le site, « Cours pour les cartes » pour le générateur, le PDF pour la personne. Aucun n'exécute le code d'un autre.
- **Plus de Markdown exporté** (« Cours complet rédigé », « Résumé du cours », « Corrections et doutes », « Transcription brute non corrigée »). Vérifié avant : aucun outil ne les lit, et leur contenu est dans « Données du cours » ou dans le dossier de travail. Remplace ce que disent `2026-12-25-dossier-d-export.md` et `2026-12-25-export-provisoire.md`. « (provisoire) » ne reste que dans le nom du PDF.
- **Les parties sont numérotées dans le pivot**, dans leur titre même. Le PDF, le site et les cartes ont ainsi le même numéro sans rien calculer. `format` passe à 2.
- **Une page n'est citée que si elle est sûre** (`page_sure`) : l'image vient du support, ou la ressemblance vaut au moins 0,9. 29 pages de la seconde sorte ont été comparées à l'œil, aucune fausse : c'est un échantillon.
- **Une diapo dont rien n'est dit n'est ni dans le PDF ni dans les cartes**, sauf si elle porte un point ouvert. Son titre de partie passe à la suivante. Les numéros gardent leurs trous, et la notice dit combien manquent.
- **Le fichier des cartes suit le format mis au point avec le générateur** (`references/formats/cours-pour-les-cartes.md`). Un point ouvert y est sans le conseil : à l'essai, il poussait l'agent à choisir à la place de la personne. Il est contrôlé à chaque export : avec un défaut, il n'est pas écrit.
- **Le nom entier de l'UE et du cours est dans les dossiers, le numéro seul de l'UE dans les fichiers.** C'est l'inverse de la règle du 25 décembre. Un titre trop long se coupe dans le nom du dossier seulement.
- **Le même cours enregistré une autre année** reçoit l'année de sa vidéo, « (2025) », et non « (2) ». Un cours recomposé n'est pas un second enregistrement.
- **La deuxième écoute tient en une ligne dans l'encadré Écart** : « a entendu la même chose », si tous les mots de la première s'y retrouvent à la suite, sinon son texte. Un modèle qui commente sans citer n'a pas réécouté : sa ligne ne change pas.
- **Un PowerPoint converti** : le PDF devient le support, puisque les pages citées sont les siennes. L'original passe dans les documents.

## Ce qui a été écarté

- Du JSON pour les cartes : le générateur sait déjà lire un texte découpé par page.
- Citer une page probable en le signalant : l'agent la citerait quand même.

## Ce qui reste ouvert

- Ce qui appartient à un autre cours, dans une vidéo qui en contient plusieurs, ne se retire pas à l'export : c'est le travail de la répartition (`2026-12-25-cours-et-videos.md`).
- Un cours à deux PDF, ou sans PDF, n'a pas de fichier pour les cartes. Aucun cours rédigé n'est dans le premier cas.
- « Page inconnue », le PowerPoint et le cours sans diapo n'ont été essayés avec aucun agent qui fabrique des cartes.
