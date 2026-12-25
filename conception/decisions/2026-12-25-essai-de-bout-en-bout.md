# Ce que l'essai de bout en bout a fait changer (25 décembre 2026)

Version 0.4.0. Un agent neuf a suivi `SKILL.md` sur une vidéo de 5 minutes, sans PDF, de la première question au bilan : 11 minutes, aucune commande en échec. Un sous-agent n'a pas l'outil Workflow : il écrivait chaque appel, l'agent de conception le lançait tel quel.

## Ce qui a été décidé

- **`livrer` copie aussi `resume.md`.** Sans PDF, le résumé demandé restait dans le dossier de travail. `--pdf-seul` ne change pas : le résumé est déjà dans le PDF.
- **Un passage fidèle au cours mais discutable va dans le bilan** (5c, étape 8). Le relecteur du résumé en signalait, et la consigne ne prévoyait que la faute de rédaction, le doute et l'écart. Le texte ne change pas : il rapporte ce que le cours dit. Le bilan dit si la remarque vient d'une source ou des seules connaissances de l'IA.
- **L'en-tête de `resume.md` nomme le modèle qui a écrit le résumé** (`resume_modele`), et non celui du texte. S'il est inconnu, la ligne disparaît, comme dans la fiche technique du PDF.
- **Les parties manquantes s'affichent en tête du texte et du résumé**, et l'étape 5a dit qu'un enregistrement coupé en est une. Elles n'étaient que dans la fiche technique du PDF : sans PDF, le lecteur croyait le cours complet.

## Ce qui n'a pas été changé

L'agent signalait aussi des consignes peu précises : voir le début d'une vidéo locale, réponses par défaut de l'étape 0, extrait mauvais à l'étape 3, `termes` et `parties` à l'étape 4. Aucune n'a causé d'erreur, à l'essai ni avant : pas de règle ajoutée.

## Ce qui reste ouvert

- Pas essayé : le PDF, la page d'écoute, un vrai doute à trancher, la voie sans workflow.
