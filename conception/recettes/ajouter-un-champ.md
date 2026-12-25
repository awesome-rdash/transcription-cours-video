# Ajouter un champ à `infos.json`, aux réglages ou à `corrections.jsonl`

Le format se décrit à un seul endroit : `<skill>/references/formats/`. Les étapes y renvoient.

## `travail/infos.json` (un cours)

1. `references/formats/infos-json.md` : nom, valeurs possibles, qui le remplit (l'agent, un script) et quand.
2. Le modèle donné à `0-suivre-cours.py creer`, dans ce même fichier, si l'agent le remplit à la création.
3. Le code qui le lit. Toujours `infos.get("champ")` : les cours déjà faits ne l'ont pas.
4. S'il s'affiche : `scripts/pdf/garde.py` ou `scripts/pdf/fiche.py`, et l'en-tête des `.md` dans `scripts/mise_en_forme/entete_des_fichiers.py`. Une information absente ne laisse ni ligne ni étiquette vide.
5. S'il doit sortir du dossier (site, export) : la liste `COURS` ou `REDACTION` de `scripts/phase2b/pivot/choisir_champs_publics.py`, et `references/formats/pivot-json.md`. Jamais un chemin de la machine ni l'autorisation.
6. S'il se reprend des réglages d'un cours à l'autre : `REPRIS` dans `scripts/cours/creation.py`.
7. Un champ rempli par un script ne s'écrit jamais à la main : le dire dans le format.

## `~/.transcription-cours-video/reglages.json` (la personne)

1. `references/formats/reglages-json.md`.
2. Le code qui le lit. Tout réglage est facultatif.
3. N'y écrire que ce que la personne a donné et accepté de garder.

## `NN.corrections.jsonl` (une ligne par correction, doute ou écart)

1. `references/formats/corrections-jsonl.md`.
2. `scripts/cours/corrections.py` pour le lire, `scripts/redaction/tableau.py` et `scripts/ecoute/donnees.py` pour le montrer, `scripts/phase2b/pivot/assembler_pivot.py` et `references/formats/pivot-json.md` pour qu'il sorte.
3. Une ligne existante ne se retire ni ne se modifie : seules des lignes et des champs s'ajoutent.
