# Réglages de l'utilisateur : `reglages.json`

`~/.transcription-cours-video/reglages.json` garde ce qui est propre à l'utilisateur, pour ne pas le redemander. Tout est facultatif : `realise_par` (nom à mettre sur le PDF), `organisme`, `logo` (chemin d'une image), `diplome`, `annee_etude`, `annee_universitaire`, `semestre`, `dossier` (fichiers de travail, par défaut), `dossier_final` (fichiers finaux, par défaut), `appareil` (`cpu` ou `cuda`), `coeurs`, `lots`, `emplacements`, `sources`. Y écrire seulement ce que l'utilisateur a donné et accepté de garder.

`emplacements` : règles de rangement par type de contenu, prioritaires sur `dossier` et `dossier_final`. Exemple :

```
"emplacements": [{"pour": "cours de la faculté", "dossier": "D:/Transcriptions/s<semestre>/<UE>",
                  "dossier_final": "G:/Mon Drive/Cours/Semestre <semestre>/<UE>", "pdf_seul": true}]
```

- Choisir la règle dont `pour` correspond au contenu ; aucune ou plusieurs : poser la question 5 de `references/questions.md`.
- `<semestre>` et `<UE>` viennent de la source ou de la personne, jamais devinés. `<UE>` est le dossier **déjà présent** qui porte ce numéro d'UE (2.5 et 2.05 sont la même, 2.1 et 2.11 non) ; son nom peut différer d'un emplacement à l'autre. Plusieurs : demander lequel. Aucun : pour le travail, le créer sur le modèle de ses voisins (`UE 2.5 Processus infectieux`) et l'annoncer avec les chemins ; pour les fichiers finaux, demander.
- `pdf_seul` : livrer avec `--pdf-seul`. Sans PDF demandé, ne rien livrer et le dire.

`sources` : sources externes que la personne a approuvées, consultées avant celles de `<regles>/2b-verifier-dans-des-sources.md`. N'en ajouter une qu'avec son accord. `ou` est une adresse, un fichier ou un dossier :

```
"sources": [{"pour": "cours de médecine", "titre": "Référentiel du collège de cardiologie, 2022", "ou": "D:/Livres/cardio.pdf"}]
```
