# Un cours n'est pas une vidéo (25 décembre 2026)

Version 0.6.0.

## Pourquoi

Le titre d'une vidéo dit le cours prévu, pas toujours le cours donné. Après un changement d'emploi du temps, une vidéo peut contenir un autre cours (inversion), finir par le début du suivant, ou commencer au milieu d'un cours dont le début est dans la voisine. Le skill supposait « une vidéo = un cours, au titre affiché » : document mal nommé, incomplet ou mélangé. Avec `plusieurs-cours.js`, l'erreur se répéterait sur dix cours sans que personne ne la voie.

## Ce qui a été décidé, avec la personne

- **Un document par cours réel**, recomposé à partir des morceaux, et non un document par vidéo avec un renvoi.
- **Un tableau dans la conversation**, pas de page à part.
- **Une alerte dès la liste, la décision après la transcription.** Les titres de diapos de la plateforme montrent souvent l'erreur sans rien télécharger, mais certaines vidéos n'en ont presque pas.

## Comment

- **Chaque vidéo garde son dossier et n'est transcrite qu'une fois.** `composer` crée un nouveau dossier avec une seule ligne de temps : les étapes 4 à 8, la page d'écoute et les workflows le voient comme un cours ordinaire, sans changement.
- **Une inversion simple suit la même voie**, avec un seul extrait. Cela double l'audio sur le disque, mais évite un second mécanisme pour renommer un dossier.
- **L'audio est réencodé** : la fréquence change d'une vidéo à l'autre. L'original reste dans le dossier de la vidéo.
- **Un refus dans `4-decouper-en-lots.py`** (`contenu_verifie`), et non une simple consigne : c'est le seul passage commun à la voie à la main et à `plusieurs-cours.js`, dont l'agent « Préparer » lance ce script.
- **Un agent Opus par enseignement** (`repartition.js`), qui propose et n'écrit rien : le morceau manquant est souvent dans une vidéo voisine, il faut les voir ensemble. Le script `apercu` condense, il ne juge pas.
- **Titre, numéro, intervenant et support ne sont pas repris de la vidéo** : ils suivent le titre affiché.

## Essayé

Sur les copies de deux vraies vidéos à cheval, avec un registre jetable :

- `repartition.js` : un agent Opus, 30 s, environ 84 000 tokens. Il a trouvé la minute du changement de cours et la suite dans l'autre vidéo.
- `composer` : 1 min 21 s pour 1 h 07 d'audio. Le codeur AAC par défaut prenait 2 min 27 s, d'où `aac_coder: fast`. Après la jointure, texte et audio coïncident à 4 ms près, mesuré en deux points.
- La dernière diapo de l'autre cours restait en tête du cours recomposé, sans parole. `recaler_diapos` la retire maintenant quand rien n'est dit dessus.
- `4-decouper-en-lots.py` accepte le cours recomposé, et refuse la vidéo répartie comme la vidéo non vérifiée. Cette dernière, donnée à `plusieurs-cours.js`, revient dans `echecs`, sans rien de rédigé.

## Ce qui reste ouvert

- Personne n'a écouté la jointure.
- L'alerte de l'étape 0, avec les titres de diapos de Panopto, n'a pas été essayée sur le site.
- Un enseignement entier, d'une dizaine de vidéos ou plus, n'a pas été essayé : la qualité et le coût d'un seul agent sur autant de vidéos restent à voir.
- Les vidéos transcrites avant cette version n'ont pas `contenu_verifie` : l'étape 4 les refuse jusqu'à leur vérification. Un cours déjà découpé et rédigé n'est pas concerné.
