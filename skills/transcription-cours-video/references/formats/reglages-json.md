# Réglages de l'utilisateur : `reglages.json`

`~/.transcription-cours-video/reglages.json` garde ce qui est propre à l'utilisateur, pour ne pas le redemander. Tout est facultatif : `realise_par` (nom à mettre sur le PDF), `organisme`, `logo` (chemin d'une image), `diplome`, `annee_etude`, `annee_universitaire`, `semestre`, `dossier` (fichiers de travail, par défaut), `dossier_final` (fichiers finaux, par défaut), `appareil` (`cpu` ou `cuda`), `coeurs`, `lots`, `emplacements`, `sources`. Y écrire seulement ce que l'utilisateur a donné et accepté de garder.

`emplacements` : règles de rangement par type de contenu, prioritaires sur `dossier` et `dossier_final`. Exemple :

```
"emplacements": [{"pour": "cours de la faculté", "dossier": "D:/Transcriptions/s<semestre>/<UE>",
                  "exports": "D:/Cours exportés", "perimetre": "IFSI",
                  "arborescence": [{"dossier": "S{semestre}"},
                                   {"dossier": "UE {ue_numero} {ue_nom}", "fichier": "UE {ue_numero}"},
                                   {"dossier": "{type} {numero} {titre}"}],
                  "dossier_final": "G:/Mon Drive/Cours/Semestre <semestre>/<UE>", "pdf_seul": true}]
```

- Choisir la règle dont `pour` correspond au contenu ; aucune ou plusieurs : poser les questions 5 et 7 de `references/questions-de-depart.md`.
- `<semestre>` et `<UE>`, dans `dossier` et `dossier_final`, viennent de la source ou de la personne, jamais devinés. `<UE>` est le dossier **déjà présent** qui porte ce numéro d'UE (2.5 et 2.05 sont la même, 2.1 et 2.11 non) ; son nom peut différer d'un emplacement à l'autre. Plusieurs : demander lequel. Aucun : pour le travail, le créer sur le modèle de ses voisins (`UE 2.5 Processus infectieux`) et l'annoncer avec les chemins ; pour les fichiers finaux, demander.
- `exports` : la racine des dossiers d'export (`references/formats/dossier-d-export.md`). `perimetre` : le grand ensemble où se range ce contenu. Les scripts prennent la règle qui a le `perimetre` du cours ; un cours qui n'en a pas prend celle de la seule règle à en avoir un.
- `arborescence` : la place du cours dans ce périmètre, du plus large au plus précis. `dossier` nomme un dossier, `fichier` entre dans le nom des fichiers (absent : le même). Garder le titre dans le dernier : le chemin y est raccourci s'il est trop long. Les accolades nomment des champs du cours (`references/formats/fiche-du-cours.md`). Un champ inconnu disparaît. Absente : `{type} {numero} {titre}`, sans dossier de semestre ni d'UE.
- `dossier_final` : où livrer une copie, en plus du dossier d'export. `pdf_seul` : la livrer avec `--pdf-seul`. Sans PDF demandé, ne rien livrer et le dire.

`sources` : sources externes que la personne a approuvées, consultées avant celles de `<regles>/2b-verifier-dans-des-sources.md`. N'en ajouter une qu'avec son accord. `ou` est une adresse, un fichier ou un dossier :

```
"sources": [{"pour": "cours de médecine", "titre": "Référentiel du collège de cardiologie, 2022", "ou": "D:/Livres/cardio.pdf"}]
```
