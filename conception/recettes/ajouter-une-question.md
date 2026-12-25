# Ajouter une question de départ

Toutes les questions sont posées en une fois, avant tout téléchargement. Une question de plus coûte à chaque usage : l'ajouter seulement si la réponse ne peut ni se lire dans la source ou les réglages, ni attendre.

1. `<skill>/references/questions-de-depart.md` : la question, sa réponse par défaut, ce qu'il faut expliquer. `<skill>/etapes/0-preparer-le-cours.md` donne leur nombre et dit lesquelles n'ont pas de défaut : le mettre à jour.
2. D'autres fichiers citent les questions par leur numéro (« question 8 »). Ajouter en fin de liste, ou chercher `question \d` dans `<skill>/` et corriger chaque renvoi.
3. Une question sur ce que la personne veut en sortie va dans `<skill>/references/questions-des-exports.md`, posé sous le numéro 7.
4. Où va la réponse : un champ de `fiche.json` ou des réglages, voir `ajouter-un-champ.md`.
5. Ce qui en dépend : l'étape qui lit ce champ, et le script s'il doit refuser sans lui.
6. `README.md` si c'est un choix que la personne doit connaître avant de commencer. `docs/textes.py` (`CHOIX`) de même.
