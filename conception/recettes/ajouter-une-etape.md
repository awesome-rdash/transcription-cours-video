# Ajouter une étape

Le numéro d'une étape est celui de ses scripts et de son fichier. Insérer une étape au milieu renumérote tout : préférer une sous-étape (5a, 5b) dans le fichier de l'étape, ou une étape en fin de liste.

1. `<skill>/etapes/N-nom.md` : le déroulé.
2. `<skill>/SKILL.md` : une ligne dans le tableau des étapes.
3. Ses scripts : `ajouter-un-script.md`.
4. `<skill>/scripts/pdf/etapes.py`, `ETAPES` : seulement si l'étape concerne le lecteur du PDF. Le rang dans la liste est le numéro affiché dans la notice.
5. `docs/textes.py` : `DETAILS`, `GROUPES`, et l'étape elle-même si elle n'est pas dans `ETAPES`. Relancer `docs/generer.py`.
6. `README.md` si la personne voit la différence.
