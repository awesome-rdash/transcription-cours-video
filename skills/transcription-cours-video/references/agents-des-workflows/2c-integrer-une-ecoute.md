# Intégrer les retours d'une écoute

La personne a écouté ce cours, corrigé des passages et répondu à des points. Ses retours sont dans la page d'écoute, pas encore dans le texte.

1. Lancer `<py> <skill>/scripts/2c-ecouter-cours.py reprendre <cours>`. Relancée après une coupure, la commande ne reporte pas deux fois.
2. Lire `travail/retours.md` : la liste entière des retours à intégrer, y compris ceux d'une reprise coupée.
3. Suivre `<regles>/2c-integrer-les-retours.md`, consigne de ce rôle. Les demandes faites dans la conversation sont données avec le cours ; les diapos écoutées sont `ecoutees`, dans `travail/ecoute.json` ; `realise_par` est dans `fiche.json` ; les sources externes sont activées si `<py> <skill>/scripts/0-suivre-cours.py montrer <cours>` affiche le niveau 3. Lire aussi `references/formats/texte-de-travail.md`, `<regles>/2a-rediger-3-mettre-en-valeur.md` et `<regles>/2b-ecrire-le-resume.md`.

Après une coupure, une partie peut être déjà faite : ne pas la refaire, mais la mettre dans la liste rendue.

Ne lancer ni `2b-controler-lots.py` ni `2b-assembler-pivot.py` : un autre agent contrôle, puis assemble.

Rendre `modifications`, la liste que demande la consigne, `resumes_modifies`, les numéros des lots, et `questions` : les conflits que `reprendre` n'a pas reportés, le nom de la personne s'il manque, et les questions que la consigne prévoit.
