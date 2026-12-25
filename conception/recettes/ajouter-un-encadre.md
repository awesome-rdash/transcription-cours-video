# Ajouter un encadré ou un repère

Un encadré est un paragraphe qui s'ouvre par un mot en gras (`**Attention** :`) et que le PDF montre avec une icône.

1. `<skill>/references/redaction/3-mettre-en-valeur.md` : quand l'écrire, et qui en décide (l'intervenant, la rédaction, la personne). S'il a un signe dans le résumé : `references/ecrire-le-resume.md` et `references/relire-le-resume.md`. S'il est à vérifier par le relecteur : `references/relecture-complete.md`.
2. `<skill>/scripts/mise_en_forme/mots_des_encadres.py` : le mot dans `ENCADRES`. `<skill>/scripts/pdf/reperes.py` : son sens dans `REPERES`.
3. `<skill>/assets/icones/<nom>.svg` : une ligne, sans couleur en dur si l'icône doit suivre celle de l'encadré.
4. `<skill>/assets/pdf/document.css` et `<skill>/assets/ecoute/ecoute.css` : la classe du même nom.
5. Si le mot est dit par nature : `DIT_PAR_NATURE` dans `<skill>/scripts/redaction/controles/oral.py`. S'il change la légende du texte : `<skill>/scripts/redaction/assemblage.py`.
6. Tests : `tests/test_pdf.py` (l'encadré sort avec son icône).
7. `docs/generer.py`.

Renommer un mot : garder l'ancien dans `ENCADRES`, avec un commentaire. Les cours déjà rédigés le portent.
