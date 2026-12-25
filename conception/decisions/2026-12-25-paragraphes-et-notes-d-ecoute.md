# Corriger par paragraphe, changer de diapo, laisser une note (25 décembre 2026)

Version 0.8.0.

## Pourquoi

Un passage est rangé sous la diapo affichée quand il est dit. Or l'intervenant change de diapo avant d'avoir fini, ou annonce la suivante. Dans la page d'écoute, la personne ne pouvait que couper et coller à la main, dans un champ qui contenait tout le texte de la diapo. Elle ne pouvait pas non plus demander à Claude d'ajouter une précision.

## Ce qui a été décidé, dans la page

- **Le texte se corrige paragraphe par paragraphe**, une puce comptant pour un paragraphe. Un tableau, une question avec sa réponse, une liste numérotée ou une puce avec ses sous-puces restent entiers. Le bloc reste l'unité enregistrée et reportée : seul l'affichage est découpé (`ecoute/paragraphes.py`).
- **« ↑ Diapo N » sur le premier paragraphe seulement, « ↓ Diapo N » sur le dernier seulement**, demandé par la personne. Le suivant récupère le bouton. L'ordre du cours est donc toujours gardé, et le bouton inverse remet le texte exactement comme avant. Deux premiers essais ont été écartés : déplacer la sélection du texte ouvert, qui semblait déplacer tout le bloc, et deux flèches par phrase, trop nombreuses.
- **On écrit dans la mise en forme même** (version 0.9.0), sans `**` ni champ à part. Les fichiers restent en Markdown : `markdown.js` y reconvertit ce qui est affiché. Un paragraphe n'est modifiable ainsi que si cette conversion redonne exactement son texte ; sinon (tableau, `❗` devenu une icône), il s'ouvre en texte brut. Sur 2 494 paragraphes de vrais cours, 15 sont dans ce cas. Aucune bibliothèque d'édition n'a été ajoutée.
- **Une liste est collée à la phrase qui l'annonce**, dans le texte comme dans les cartes de points à trancher, demandé par la personne.
- **Une seule phrase** : la mettre d'abord dans son propre paragraphe, avec Entrée.
- **« Ajouter un paragraphe »**, qui va tel quel dans le document.
- **« Note pour Claude », une par diapo** : une précision ou une demande, que Claude traite en intégrant les retours. Une note en attente bloque le PDF, comme une correction.

## Ce qui a été décidé, ensuite

- **Un déplacement est une seule action du serveur** : deux enregistrements séparés pourraient perdre le paragraphe si l'un des deux manque.
- **« Revenir au texte d'avant » vaut pour les deux diapos ensemble**, et le bouton le dit. Les autres corrections de ces diapos partent avec.
- **Même règle à la reprise** : si le texte d'un des deux blocs a changé entre-temps, aucun des deux n'est reporté.
- **La liste des retours dit « PASSAGES DÉPLACÉS »** : l'agent qui intègre ne les remet pas en place, et vérifie `🗣`, les lignes de corrections et le résumé.
- **Une précision que l'intervenant n'a pas dite commence par « Précision de <nom> »** : le document rapporte un cours, le lecteur doit savoir qui parle. Un paragraphe que la personne écrit elle-même dans le texte reste tel quel.
- **Les temps ne changent pas** : ni les diapos, ni la transcription brute, ni l'heure d'un doute.
- **Le rédacteur range lui-même les cas évidents**, entre deux diapos voisines de son lot ; le relecteur Opus le vérifie. Dans le doute, la phrase reste où elle a été dite.

## Ce qui reste ouvert

- Ni la consigne de rédaction, ni l'intégration d'un passage déplacé ou d'une note n'ont été essayées avec un vrai agent.
- Entre deux lots, le rédacteur ne peut rien déplacer : seule la page le permet.
