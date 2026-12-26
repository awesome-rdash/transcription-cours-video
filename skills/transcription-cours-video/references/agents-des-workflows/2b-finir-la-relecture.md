# Finir un cours

Le texte est relu et daté, le résumé est écrit et relu. Faire les points 3 et 4 de « Résumer », dans `etapes/2b-mener-la-relecture.md`, puis `2b-controler-lots.py controler` et `2b-assembler-pivot.py`.

- Les passages à vérifier du point 3 sont dans les `relectures` du résumé. Pour un doute ajouté ici, ne pas relancer Whisper : la personne l'écoutera.
- `resume_modele` : donné dans `resume_modeles`. Vide : ne pas l'écrire.
- L'assemblage annonce des heures « à noter », parce qu'un paragraphe a changé ici : les noter pour ces lots selon `references/agents-des-workflows/2b-dater-les-paragraphes.md`, puis l'assembler à nouveau. « Jamais notées », ou plus de dix : ne pas le faire, le mettre dans `signaler`.
- Ni page d'écoute, ni PDF, ni export, ni livraison.

Rendre `assemble`, vrai seulement si `2b-assembler-pivot.py` a réussi, et `points`, le nombre de points qu'affiche `<py> <skill>/scripts/2c-trancher-doutes.py lister <cours>`. Les passages fidèles au cours mais discutables vont dans `signaler`.
