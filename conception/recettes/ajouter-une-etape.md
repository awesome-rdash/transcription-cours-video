# Ajouter une étape

Une étape porte le numéro de sa phase (0, 1, 2a, 2b, 2c ou 3), comme son fichier et ses scripts. Plusieurs étapes peuvent avoir le même numéro : en ajouter une ne renumérote rien. Leur ordre est celui du tableau de `SKILL.md`. Souvent, une partie de plus dans le fichier d'une étape suffit.

1. `<skill>/etapes/N-nom.md` : le déroulé.
2. `<skill>/SKILL.md` : une ligne dans le tableau des étapes.
3. Ses scripts : `ajouter-un-script.md`.
4. `<skill>/scripts/phase3/pdf/etapes_du_skill.py`, `ETAPES` : seulement si l'étape concerne le lecteur du PDF. La notice affiche son rang dans la liste ; `docs/`, le numéro de sa phase, pris dans le nom de ses scripts.
5. `docs/textes.py` : `DETAILS`, `GROUPES`, et l'étape elle-même si elle n'est pas dans `ETAPES`. Relancer `docs/generer.py`.
6. `README.md` si la personne voit la différence.
