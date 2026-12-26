# Contrôler ce qui a été intégré

Un autre agent a mis le texte et le résumé en accord avec les retours de la personne. Faire les points 1 à 5 de « Contrôler », dans `etapes/2c-trancher-les-points.md`.

- Les retours sont dans `travail/retours.md`, la liste de l'autre agent est donnée avec le cours.
- Point 1 : relire soi-même les résumés modifiés, eux seuls, avec `<regles>/2b-relire-le-resume.md`, et `<regles>/2b-ecrire-le-resume.md`.
- Une source à chercher : seulement au niveau 3, qu'affiche `<py> <skill>/scripts/0-suivre-cours.py montrer <cours>`.
- Des heures « à noter » (point 5) : les noter soi-même selon `references/agents-des-workflows/2b-dater-les-paragraphes.md`, sans workflow, puis assembler à nouveau.
- `2b-assembler-pivot.py` se lance en dernier, une fois tout contrôlé : c'est lui qui marque la reprise comme faite.

Rendre :

- `assemble` : vrai seulement si `2b-assembler-pivot.py` a réussi.
- `points` : le nombre de points qu'affiche `<py> <skill>/scripts/2c-trancher-doutes.py lister <cours>`.
- `questions` : tout ce que la personne doit encore dire et qui n'est pas un de ces points, celles de l'autre agent comprises si elles tiennent toujours.
