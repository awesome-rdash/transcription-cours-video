# Ajouter un champ à `fiche.json`, aux réglages ou à `corrections.jsonl`

Le format se décrit à un seul endroit : `<skill>/references/formats/`. Les étapes y renvoient.

## `fiche.json` (un cours)

1. `references/formats/fiche-du-cours.md` : nom, valeurs possibles, qui le remplit (l'agent, un script) et quand.
2. Le modèle donné à `0-suivre-cours.py creer`, dans ce même fichier, si l'agent le remplit à la création.
3. Le code qui le lit. Toujours `infos.get("champ")` : les cours déjà faits ne l'ont pas. Une valeur d'office ou des valeurs à refuser : une seule fonction les connaît, comme `scripts/dossier_du_cours/niveau_de_relecture.py`, et `creer` et `completer` l'appellent.
4. S'il s'affiche ou doit sortir du dossier (PDF, Markdown, site) : d'abord le pivot, seul lu par les exports. La liste `COURS` ou `REDACTION` de `scripts/phase2b/pivot/choisir_champs_publics.py`, et `references/formats/pivot-json.md`. Jamais un chemin de la machine ni l'autorisation.
5. Puis où il s'affiche : `scripts/phase3/pdf/page_de_garde.py` ou `scripts/phase3/pdf/fiche_technique_du_pdf.py`, et l'en-tête de `transcription-brute.md` dans `scripts/mise_en_forme/entete_des_fichiers.py`. Une information absente ne laisse ni ligne ni étiquette vide.
6. S'il se reprend des réglages d'un cours à l'autre : `REPRIS` dans `scripts/dossier_du_cours/creer_cours.py`.
7. Un champ rempli par un script ne s'écrit jamais à la main : le dire dans le format.

## `exports.json` (ce que la personne veut en sortie)

1. `references/formats/exports-json.md`, et la question dans `references/questions-des-exports.md`.
2. Le script d'entrée de l'export, qui le lit par `scripts/dossier_du_cours/exports_voulus.py` et donne la valeur à `phase3/`. Ni `fiche.json`, ni le pivot, ni un script des phases 1 et 2 ne changent.

## `~/.transcription-cours-video/reglages.json` (la personne)

1. `references/formats/reglages-json.md`.
2. Le code qui le lit. Tout réglage est facultatif.
3. N'y écrire que ce que la personne a donné et accepté de garder.

## `NN.corrections.jsonl` (une ligne par correction, doute ou écart)

1. `references/formats/corrections-jsonl.md`.
2. `scripts/texte_de_travail/corrections_jsonl.py` pour le lire, `scripts/phase3/markdown/tableau_des_corrections.py`, `scripts/mise_en_forme/justification_des_points.py` et `scripts/phase2c/ecoute/donnees_page_ecoute.py` pour le montrer, `scripts/phase2b/pivot/assembler_pivot.py` et `references/formats/pivot-json.md` pour qu'il sorte.
3. Une ligne existante ne se retire ni ne se modifie : seules des lignes et des champs s'ajoutent.
