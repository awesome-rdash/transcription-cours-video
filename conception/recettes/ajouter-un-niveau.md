# Ajouter un niveau de relecture

Un niveau ajoute une passe au précédent. Il dit ce qui est attendu, jamais ce qui est fait.

1. **La passe.** Sa consigne : un fichier `2b-<verbe>-<objet>.md` dans **chaque** profil de `<skill>/regles/`, et son nom dans `ROLES` (`tests/test_depot.py`).
2. **La table et l'ordre des passes** : `<skill>/etapes/2b-mener-la-relecture.md`, seul. Aussi « Changer de niveau » : quoi refaire pour un cours déjà relu.
3. **Les valeurs permises** : `<skill>/scripts/dossier_du_cours/niveau_de_relecture.py`. Le test qui refuse la nouvelle valeur change avec lui.
4. **Les comparaisons à un niveau.** Celles qui disent « égal à 3 » deviennent « 3 ou plus ». Les trouver toutes : `git grep -n niveau -- skills tests`. Aujourd'hui :
   - `<skill>/workflows/2-produire-texte-du-cours.js` et `<skill>/workflows/2-rediger-lots.js` : valeurs permises et sources externes ;
   - `scripts/phase3/pdf/fiche_technique_du_pdf.py` : ligne des sources ;
   - `scripts/phase2b/pivot/calculer_etat_provisoire.py` : 2 ou plus, rien à changer si la passe ne rend pas un cours provisoire ;
   - les consignes qui écrivent « niveau 3 » dans `<skill>/SKILL.md`, `<skill>/etapes/`, `<skill>/references/` et `<skill>/regles/`.
5. **Les workflows** : l'agent qui fait la passe, et sa consigne (`2b-enqueter-apres-relecture.md` si elle suit la relecture). Sa voie de repli dans `<skill>/references/travailler-sans-workflow.md`.
6. **La question** : la 11 de `<skill>/references/questions-de-depart.md`, puis `<skill>/references/formats/fiche-du-cours.md` et `<skill>/references/formats/pivot-json.md`, qui disent ce que vaut chaque niveau.
7. **Les tests** : `tests/test_workflows.py` à chaque niveau, avec et sans deuxième lecture ; `tests/test_pivot_du_cours.py` pour l'état provisoire.
8. `README.md`, `docs/textes.py`, et une décision datée.

## Un niveau qui ajoute du contenu

« Compléter le cours par les sources » a été demandé pour plus tard, comme niveau 4, et n'est pas construit. Il ne tient pas dans la phase 2 : ce qu'il ajoute n'a pas été dit par l'intervenant, donc il lui faut une table à part dans le pivot, un encadré distinct dans chaque export, et le site et le générateur de cartes doivent le reconnaître. Le relevé est dans `conception/plans/2026-12-25-refactor-trois-phases.md`, section 7.
