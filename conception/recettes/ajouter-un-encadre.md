# Ajouter un encadré ou un repère

Un encadré est un paragraphe qui s'ouvre par un mot en gras (`**Attention** :`) et que le PDF montre avec une icône.

1. `<skill>/regles/<profil>/2a-rediger-3-mettre-en-valeur.md` : quand l'écrire, et qui en décide (l'intervenant, la rédaction, la personne). S'il a un signe dans le résumé : `2b-ecrire-le-resume.md` et `2b-relire-le-resume.md`, au même endroit. S'il est à vérifier par le relecteur : `2b-relire-le-texte.md`.
2. `<skill>/regles/<profil>/profil.json`, `encadres` : `mot`, `genre` (classe CSS et icône), `sens` (sa ligne en tête du texte rédigé, dans le PDF). L'ordre est celui de ces lignes ; `apres_ecart` place la ligne après Écart. Un encadré commun à tous les profils : `ENCADRES_DU_MOTEUR`, dans `<skill>/scripts/texte_de_travail/marques_du_texte.py`, et `<skill>/references/formats/texte-de-travail.md`.
3. `<skill>/assets/icones/<genre>.svg` : une ligne, sans couleur en dur si l'icône doit suivre celle de l'encadré.
4. `<skill>/assets/3-pdf/mise-en-page.css` et `<skill>/assets/2c-ecoute/page-ecoute.css` : la classe du même nom. Un `genre` qui existe déjà évite les points 3 et 4.
5. Toujours dans `profil.json` : `dit_par_nature` si 🗣 porte sur ce que l'intervenant demande, pas sur les mots (le contrôle de 🗣 le saute) ; `legendes` si la légende du texte change.
6. Tests : `tests/test_phase3_pdf.py` (l'encadré sort avec son icône).
7. `docs/generer.py`.

Renommer un mot : garder l'ancien dans `encadres`, avec `"ancien": true`. Les cours déjà rédigés le portent.
