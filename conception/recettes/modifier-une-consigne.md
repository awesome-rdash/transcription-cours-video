# Modifier une consigne

Les consignes de `<skill>/SKILL.md`, `etapes/`, `references/` et `regles/` ont été réglées par l'expérience : chaque phrase répond à une erreur constatée. Les changer avec la même prudence que du code.

1. **Trouver le domicile** de la règle : chercher ses mots dans `<skill>/`. Si elle est à deux endroits, la garder à un seul et mettre un renvoi à l'autre. Ce qu'est un bon texte : `regles/<profil>/`. Comment le skill tourne : `etapes/` ou `references/`.
2. **Modifier là**, en gardant la forme du fichier : impératif, phrases courtes, un exemple quand la règle est fine.
3. **Dire pourquoi** dans la consigne quand la raison aide à l'appliquer (« sinon le cours n'est plus reconnu comme fait »).
4. **Vérifier qui lit le fichier.** Un fichier de `regles/`, `references/formats/corrections-jsonl.md` ou `references/formats/texte-de-travail.md` est donné seul à un sous-agent : il ne peut pas renvoyer à `SKILL.md`. `<regles>` et `<skill>` lui sont donnés avec sa demande.
5. **Une règle dont l'oubli abîme le document** ne tient pas par une phrase : ajouter un refus dans un script (un module `refuser_<objet>.py`, dans le paquet qui sait le vérifier) ou un contrôle (`ajouter-un-controle.md`).
6. **Noter la décision** dans `conception/decisions/AAAA-MM-JJ-sujet.md` : le retour qui l'a provoquée, ce qui a été décidé, ce qui reste ouvert. Aucun contenu de cours dans ce fichier.
7. La consigne de rédaction est une liste de six fichiers, donnée par `2a-rediger-1-situer.md`, `2b-relire-le-texte.md` et `references/travailler-sans-workflow.md` : y ajouter un fichier oblige à corriger les trois.
8. Tailles : `SKILL.md` 100 lignes au plus, un autre fichier 120. Au-delà, le fichier porte deux sujets.

Ne pas ajouter une règle pour un cas vu une seule fois sans se demander si une règle existante, mieux dite, le couvrait.
