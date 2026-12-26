# Fiche technique : `fiche-technique.json`

À la racine du dossier du cours. Dit comment et quand le texte a été produit, pour un autre programme, par exemple un site. Écrit dès la fin de la transcription (ou l'import de sous-titres, ou la recomposition d'un cours), sans attendre ni rédaction, ni relecture, ni PDF, puis à chaque `5-controler-et-assembler.py assembler`. **Ne jamais le modifier à la main** : `0-suivre-cours.py completer` corrige `travail/infos.json` et la fiche, sans en changer la date ni la version. Il reste dans le dossier de travail, `livrer` ne le copie pas.

| Clé | Contenu |
|---|---|
| `date` | date et heure de la transcription, puis du dernier assemblage |
| `outil` | `outil` (son nom), `version` (celle qui a fait cette transcription ou cet assemblage), `auteur`, `licence`, `depot` |
| `cours` | `id` (stable, pour relier la fiche à autre chose), `titre`, `type`, `numero` (de la séance dans l'UE), `date_video`, `duree` en secondes (de la première à la dernière parole du cours, sans les blancs du début et de la fin ; celle de l'enregistrement est `transcription.duree_audio`), `intervenants` et `auteurs_support` (listes de `nom` et `statut`, celui-ci absent si inconnu), `organisme` (l'université), `diplome`, `annee_etude`, `annee_universitaire`, `semestre`, `ue_numero`, `ue_nom`, `ressource`, `lien`, `date_acces`, `realise_par`, `partage`, `manques` : champs de `references/formats/infos-json.md`. `fichier` : le nom seul, sans son chemin. `extraits`, dans un cours recomposé : les vidéos d'origine (`id`, `titre`, `lien`, `date_video`, `debut` et `fin` en secondes). `repartie_dans`, dans une vidéo répartie : les `id` des cours qui en sont tirés, à montrer à sa place |
| `transcription` | `version_outil` (celle qui a transcrit), `date`, `logiciel`, `modele`, `langue`, `materiel`, `appareil`, `duree_audio` et `calcul_s` en secondes, `mots` |
| `redaction` | absente sur une simple transcription. `redaction_modele`, `redaction_effort`, `relecture_modele`, `resume_modele`, `relecture_humaine` : `par` (nom du relecteur), `date`, `ecoutees` sur `total`, `unite` ; absente si personne n'a relu |
| `verification` | absente tant que le texte n'est pas rédigé. nombre de `corrections`, `doutes`, `ecarts` et `doutes_maintenus` ; `sources` citées (`titre`, `lien`) |

Dates au format ISO 8601. Une information inconnue est absente, jamais vide. `version_outil` manque sur les transcriptions faites avant la 0.10.0, `outil.version` sur les fiches de ces mêmes cours créées après coup sans PDF pour la donner, `logiciel` sur un cours parti de sous-titres.

N'y sont pas, exprès : `accord` et les chemins de la machine.
