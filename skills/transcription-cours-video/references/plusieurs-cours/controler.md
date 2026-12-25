# Contrôler ce qui a été intégré

Un autre agent a mis le texte et le résumé en accord avec les retours de la personne. Faire 6c, dans `etapes/6-trancher.md`, points 1 à 4.

- Les retours sont dans `travail/retours.md`, la liste de l'autre agent est donnée avec le cours.
- Point 1 : relire soi-même les résumés modifiés, eux seuls, avec `<regles>/2b-relire-le-resume.md`, et `<regles>/2b-ecrire-le-resume.md`.
- Une source à chercher : seulement si `sources_externes` est vrai dans `travail/infos.json`.
- `assembler` se lance en dernier, une fois tout contrôlé : c'est lui qui marque la reprise comme faite.

Rendre :

- `assemble` : vrai seulement si `assembler` a réussi.
- `points` : le nombre de points qu'affiche `<py> <skill>/scripts/6-trancher-doutes.py lister <cours>`.
- `pdf` : le champ `pdf` de `travail/infos.json` : `non` pour faux ou absent, `oui` pour vrai, `protégé`.
- `questions` : tout ce que la personne doit encore dire et qui n'est pas un de ces points, celles de l'autre agent comprises si elles tiennent toujours.
