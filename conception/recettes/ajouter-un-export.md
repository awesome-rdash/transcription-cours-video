# Ajouter un export

Word, EPUB, un autre PDF. D'un cours, un export ne lit que `pivot.json` et les fichiers qu'il désigne (`<skill>/references/formats/pivot-json.md`). L'avertissement sur les droits, à reprendre dans tout document, est dans `<skill>/credits.json`. Ni la fiche, ni le pivot, ni un fichier des phases 1 et 2 ne changent. De la phase 0, seulement `PAQUETS` (`phase0/etat_environnement.py`), avec `<skill>/scripts/requirements.txt`, si une bibliothèque s'ajoute. `tests/test_frontieres.py` le garde.

Un autre programme (site, cartes) n'est pas un export : il lit le dossier d'export. Un fichier à sa mesure en est un, comme « Cours pour les cartes ». S'il lui manque une donnée, c'est le pivot qui change (`ajouter-un-champ.md`).

1. **Le nom.** Une ligne dans `TYPES`, `<skill>/scripts/phase3/dossier/nommer_fichiers_export.py` : clé, libellé, et si le fichier change quand la personne tranche. Lui seul écrit ce libellé. Une extension plus longue que `.docx` : revoir `RESERVE`.
2. **Le contenu.** `<skill>/scripts/phase3/<format>/composer_document_<format>.py`, qui reçoit le pivot. Partir de `cours_redige` (`phase3/markdown/composer_cours_redige.py`), comme le PDF : l'encadré de chaque point ouvert y est déjà. Dire « provisoire » et ses `raisons` dans le document. Quelles diapos montrer et sous quel titre : `phase3/diapos_exportees/`, pour que tous les exports disent les mêmes numéros.
   Un fichier texte vite fait n'a pas besoin de script : `poser_fichiers` l'écrit, comme celui de `phase3/cartes/`.
3. **La place dans le dossier.** `poser_fichiers`, dans `phase3/dossier/ecrire_dossier_export.py`, écrit le fichier et l'inscrit dans `fichiers`. Un export refait le dossier entier et **retire tout fichier listé avant et pas reposé** : un fichier long à produire doit être repris de l'export d'avant s'il n'est pas plus ancien que le pivot, comme `pdf_a_jour` le fait dans `lire_donnees_exportees.py`. **Chaque script d'export reprend les fichiers longs des autres** : les deux d'aujourd'hui reprennent le nouveau, et le nouveau reprend le PDF, comme `3-exporter-dossier.py`. Sinon, faire l'un efface l'autre.
4. **Le script.** `<skill>/scripts/3-exporter-<format>.py`, sur le modèle de `3-exporter-pdf.py`, sauf pour le PDF, à reprendre (point 3) : `refuser_pivot_perime` toujours, `refuser_provisoire` avec `--definitif`. Le reste : `ajouter-un-script.md`.
5. **La livraison ailleurs** : `phase3/dossier/copier_dossier_export.py`, si le fichier doit y aller ou peut y aller seul.
6. **Le choix de la personne** : « `exports.json` », dans `ajouter-un-champ.md`.
7. **Les consignes** : `<skill>/references/formats/dossier-d-export.md`, `<skill>/etapes/3-exporter-le-cours.md`, `<skill>/references/agents-des-workflows/3-exporter-un-cours.md`, et le schéma de retour de `<skill>/workflows/3-exporter-cours.js`.
8. **Les tests** : `tests/test_phase3_<format>.py`, et `tests/test_phase3_dossier.py` : le nouveau fichier et le PDF restent quel que soit l'export relancé, partent quand le pivot est plus récent, changent de nom en devenant définitifs.
9. `README.md` et `docs/generer.py`.

## Un autre PDF

Une autre feuille de style dans `<skill>/assets/3-pdf/`, choisie par une option de `3-exporter-pdf.py` et lue par `phase3/pdf/composer_document_html.py`. Les points 1 et 3 seulement s'il s'ajoute au premier au lieu de le remplacer.
