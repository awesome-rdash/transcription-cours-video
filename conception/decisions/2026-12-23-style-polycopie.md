# Décisions à reprendre en conception du skill `transcription-cours-video` (23/12/2026)

Point de départ : retour de Justin sur un cours transcrit. Ce fichier ne reprend aucun contenu du cours.

État à cette date, avant la refonte du même jour (`2026-12-23-un-fichier-un-sujet.md`) : les chemins cités sont ceux d'alors.

## 1. Retour d'origine

- Beaucoup de formulations orales.
- Des paragraphes de 10 lignes : sauts de ligne, ou 2 à 3 niveaux de puces.
- Une énumération (plusieurs surveillances) en puces, pas en liste à virgules.
- Un « il faut savoir » à remplacer par un encart « À savoir » qui énonce le fait.
- Les questions des participants avec leur réponse dans un encart dédié.

## 2. Décidé par Justin

- Essayer le style polycopié (impersonnel), puis validé après lecture de la v2 (« ok, ça me va »).
- Refaire le cours dans un dossier v2, sans écraser l'existant.
- Faire relire la v2 par Opus pour vérifier que Sonnet n'avait rien simplifié ni mal interprété.

## 3. Fait dans le skill (non commité, par-dessus des changements déjà non commités)

- `references/redaction.md` : style polycopié, 50 mots au plus par paragraphe, puces dès 3 éléments
  (3 niveaux, retrait de 4 espaces), « À savoir » qui énonce le fait et jamais « Important » à sa place,
  encart « Question » / « Réponse », « (question non audible) ».
- `scripts/mise_en_page.py` : encadré « Question », son repère dans la notice, saut de ligne avant « Réponse ».
- `assets/question.svg`, `assets/document.css`, `assets/ecoute.css` : icône et couleurs.
- Notice resserrée (8,6 pt, interligne 1,32) : elle débordait sur une deuxième page.
- `scripts/redaction.py` : `controler` signale les blocs de plus de 60 mots.
- `tests/test_skill.py` : 59 tests passaient après ces changements.

## 4. Leçons de la relecture Opus (propositions, rien de décidé)

La condensation en style polycopié a fait passer le texte de 68 % à 53 % de l'oral (56 % après correction).
Aucun chiffre faux ni négation inversée, mais :

1. **Nuances perdues** (« peut », « un peu », « juste », « risque de », « le plus souvent ») et conseils devenus
   des interdictions. Proposition : dans `redaction.md`, dire que le passage à l'impersonnel ne change ni la
   modalité ni la force d'un conseil, avec des exemples.
2. **Liens et portées changés** par la mise en puces : une phrase d'introduction qui étend une propriété à toute
   la liste ; un tic d'énumération (« déjà », « d'abord ») lu comme une condition de temps.
3. **Demandes d'apprentissage perdues** ou mises sous « Important » (« vous notez », « vous n'avez plus qu'à
   apprendre »). Proposition : lister ces tournures, et les rechercher dans la relecture.
4. **🗣 posés sur du contenu affiché**, très nombreux : une puce par élément multiplie les marques à vérifier.
   Proposition : vérifier chaque 🗣 sur l'image, ou un contrôle contre `texte de la diapo`.
5. **Encadré « À savoir » sans contenu** (renvoi à ce qui est « en gras sur la diapo ») : l'interdire.
6. **Résumé qui dérive du texte** : éléments présents d'un côté et pas de l'autre.
7. **Décision humaine « garder l'oral » non respectée** par la réécriture. Proposition : lors d'une réécriture,
   relire les `decision` de `NN.corrections.jsonl` une par une.

## 5. Défauts de procédure constatés

- La v2 a été publiée **sans** la relecture Opus que `SKILL.md` impose « toujours » : Justin a dû la demander.
- `SKILL.md` ne décrit pas la réécriture d'un cours déjà relu. Fait à la main : retrait de `relecture_humaine`,
  `relecture_modele`, `livres`, `ecoute_humaine` dans `infos.json`, suppression de `travail/ecoute.json`.
- `controler_nombres` (`scripts/redaction.py`) signale du bruit : les lignes `support : …, page N` de `NN.md`
  ne sont pas retirées de la source (numéros de page et année du nom de fichier signalés « non repris »).
- Le site de la promo ne lit que sous son dossier `sources` : il a fallu y copier le dossier du cours à la main.

## 6. Questions ouvertes

- La règle des 50 mots et des puces systématiques est-elle à garder telle quelle, vu les erreurs de condensation ?
- « À savoir » : quand la formule dictée par la personne est ambiguë, faut-il lui proposer une variante ?
- Que faire d'un écart oral / diapo découvert après les décisions (nouvelle question, ou note dans le texte) ?
