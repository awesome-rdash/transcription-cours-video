# La fiche technique et la notice, une page chacune (26 décembre 2026)

Demandé par la personne.

- **Les repères passent de la notice au début du texte rédigé**, juste sous son titre : c'est là qu'on en a besoin. Dans le PDF, ils remplacent la légende écrite dans `texte-redige.md`, qui dit la même chose sans les icônes. Le fichier `.md` garde la sienne.
- **Fiche technique : deux informations par ligne** quand elles y tiennent, une seule sinon.
- **La notice ne répète pas la fiche technique.** Elle est la même pour tous les documents ; sa colonne « Pour ce document » disparaît. Ce qu'elle seule disait (origine des diapos, nombre de corrections, doutes et écarts tranchés ou maintenus, date du PDF) passe dans la fiche, et le bandeau rouge ne le redit plus. Le nombre de lots, qui n'apprend rien au lecteur, n'est plus affiché.
- **Une page chacune, toujours.** Si la fiche (beaucoup de sources), le sommaire ou la notice dépasse, `assets/pdf/placement.js` la réduit juste assez, jusqu'à 60 % au plus.
- **« Source » : un seul bloc, en haut, sur toute la largeur, dans l'ordre de préséance** : cours avec son numéro de séance (en gras), UE et période, diplôme, structure et intervenants, mise en ligne et accès, lien d'origine, licence d'utilisation, notes (parties manquantes). La personne qui a fait le document et le nom du fichier de support n'y sont plus : ils restent dans `fiche-technique.json`.
- **Dessous, « Outil » et « Sources externes » côte à côte.** Dans les sources consultées pour les doutes et les écarts, seul le nom du document est en italique, comme dans une bibliographie. `cours/reference.py` le repère dans « organisme, titre, année » : règles essayées sur les 371 sources déjà citées, sans champ de plus à remplir. Quelques formes rares gardent un mot de trop en italique (nom de revue, « institut vétérinaire »).
- **« Transcription audio » et « Rédaction, résumé et relecture » sont des sous-titres du bloc « Outil ».**
- **Relecture humaine : le nom, puis la date, chacun sur sa ligne.** Une relecture partielle ajoute son étendue.
- **Mot non compris, questions inaudibles : on dit que c'est le cas, sans les heures.** `cours/manques.py` les retire à l'affichage, pour les cours déjà rédigés. Un enregistrement coupé garde la sienne : elle dit ce qui manque.
