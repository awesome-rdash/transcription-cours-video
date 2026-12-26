# Architecture du skill

Pour l'agent de conception. `<skill>` est `skills/transcription-cours-video/`.

## Trois phases, deux contrats

```
0. préparer → 1. récupérer → [sources/] → 2a, 2b, 2c → [pivot.json] → 3. exporter → dossier d'export
                            contrat 1→2                contrat 2→3
```

| Phase | Fait | Rend |
|---|---|---|
| 0. Préparer | installer, poser les questions, tenir le registre des cours | la fiche du cours |
| 1. Récupérer | audio, vidéo, documents, support, diapos | `sources/` et `images/` (`references/formats/sources-du-cours.md`) |
| 2a. Transcrire et rédiger | Whisper, répartition des vidéos en cours, rédaction | les lots rédigés |
| 2b. Relire | contrôles, relecture par Opus, autres passes selon le niveau, résumé, assemblage | `pivot.json` (`references/formats/pivot-json.md`) |
| 2c. Écouter | écoute humaine, points tranchés, retours intégrés | `pivot.json`, refait |
| 3. Exporter | PDF, dossier d'export, livraison | ce que lisent la personne, le site et le générateur de cartes (`references/formats/dossier-d-export.md`) |

- **Une source de plus ne touche que la phase 1, un export de plus que la phase 3.** Le contraire est un signe que le contrat est mal placé. Deux exceptions, pour la phase 0 : reconnaître une vidéo d'une nouvelle plateforme (`dossier_du_cours/registre_des_cours.py`), installer une bibliothèque.
- **Les règles sont à part du moteur.** Ce qu'est un bon texte : `regles/<profil>/`. Comment le skill tourne : tout le reste. Changer l'un ne touche pas l'autre.
- **Aucun autre programme n'exécute ni n'importe un fichier du skill.** Il lit le dossier d'export.

Pourquoi : `decisions/2026-12-25-trois-phases-et-pivot.md` et `decisions/2026-12-25-profils-de-regles.md`.

## Vue d'ensemble

```
<skill>/
  SKILL.md        sommaire lu à chaque usage : but, règles jamais négociables, tableau des étapes
  etapes/         une étape = un fichier, lu au moment de la faire
  references/     lu seulement quand une étape y renvoie
  regles/         un dossier par profil : ce qu'est un bon texte, et comment on le relit
  scripts/        ce qui est mécanique
  workflows/      enchaînements d'agents, lancés par l'outil Workflow
  assets/         style, icônes, page d'écoute
  credits.json    version et crédits affichés dans le PDF
conception/       ces consignes, hors du skill : l'agent de génération ne les lit pas
docs/             documentation visuelle, écrite par docs/generer.py
tests/            un fichier de tests par paquet, ou par dossier d'une phase
```

## Nommer un fichier

Un nom se comprend seul, hors de son dossier : ce que fait le fichier (verbe et objet), ou ce qu'il décrit. Au moins deux mots. Deux fichiers de code, ou deux fichiers d'`assets/`, n'ont jamais le même nom.

| Fichier | Forme | Exemple |
|---|---|---|
| script, étape, workflow, consigne de règles, consigne d'agent | `<phase>-<verbe>-<objet>` | `2b-assembler-pivot.py` |
| module d'une phase | `phase<N>/[<sujet>/]<verbe>_<objet>.py` | `phase2b/controles/controler_nombres.py` |
| module partagé | `<paquet partagé>/<nom précis>.py`, sans numéro | `sources_du_cours/trouver_audio.py` |
| ressource d'une phase | `assets/<phase>-<sujet>/<nom>.<ext>` | `assets/2c-ecoute/lecteur-audio.js` |
| autre référence | `references/[<sujet>/]<nom précis>.md`, sans numéro | `references/formats/pivot-json.md` |

- Le numéro est celui de la phase, pas un rang : plusieurs étapes portent le même. Leur ordre est celui du tableau de `SKILL.md`.
- Un workflow qui couvre toute la phase 2 porte `2`.
- Python n'importe pas un nom qui commence par un chiffre : le numéro d'un module est dans son dossier.
- Exceptions : `profil.json`, `regles-de-chaque-agent.md`, et une icône, au nom du `genre` de son encadré.

## Consignes (`.md` du skill)

| Dossier | Contenu | Lu par |
|---|---|---|
| `SKILL.md` | but, « ne jamais modifier le skill », démarrer, règles jamais négociables, tableau étape, fichier, scripts | l'agent, toujours |
| `etapes/N-nom.md` | le déroulé d'une étape de la phase N : commandes, ordre, ce qu'on dit à la personne | l'agent, à cette étape |
| `references/questions-de-depart.md`, `questions-des-exports.md` (ce que la personne veut en sortie), `installer-environnement.md`, `reecrire-un-cours.md`, `repartir-les-cours.md`, `plusieurs-cours.md`, `ecouter-sans-claude.md`, `migrer-les-anciens-cours.md` | un sujet annexe | l'agent, sur renvoi |
| `references/agents-des-workflows/` | une consigne par rôle de `1-titrer-diapos.js`, `2-produire-texte-du-cours.js`, `2b-dater-paragraphes.js`, `2c-reprendre-cours.js` et `3-exporter-cours.js`, et `regles-de-chaque-agent.md`, lue par tous les rôles de `2-produire-texte-du-cours.js`, `2c-reprendre-cours.js` et `3-exporter-cours.js`. Elles renvoient aux fichiers d'étape sans les recopier | le sous-agent |
| `references/travailler-sans-workflow.md` | ce que chaque workflow fait, avec des sous-agents lancés à la main | l'agent, si l'outil Workflow manque |
| `references/plateformes/` | une plateforme par fichier | l'agent, selon la source |
| `references/formats/` | contrats de données : `reglages.json`, `fiche.json` (décrit dans `fiche-du-cours.md`), `sources/`, contrat entre la phase 1 et la suite, `corrections.jsonl`, texte de travail (marques et encadrés), dossier du cours, `exports.json`, `sources-consultees.json`, et deux contrats écrits pour quelqu'un qui n'a pas le code : `pivot.json`, seul lu par les exports, et le dossier d'export | l'agent, le concepteur, et les sous-agents pour `corrections-jsonl.md` et `texte-de-travail.md` |

### Les règles d'écriture : `regles/<profil>/`

Les étapes et les workflows écrivent `<regles>` pour ce dossier (défini dans `SKILL.md`). Le champ `profil` de `fiche.json` le choisit, `cours-ifsi` par défaut. Chaque profil a un fichier par rôle et un `profil.json` : un test le vérifie.

| Fichier | Rôle |
|---|---|
| `2a-reperer-les-cours.md` | sous-agent Opus qui compare les vidéos d'un enseignement à leur titre, sans rien écrire |
| `2a-rediger-1-situer.md` à `2a-rediger-4-se-relire.md` | sous-agent Sonnet qui rédige un lot, à lire en entier, dans l'ordre |
| `2b-relire-le-texte.md` | sous-agent Opus qui relit le texte et corrige les fautes de rédaction |
| `2b-verifier-dans-des-sources.md` | qui vérifie les doutes et les termes dans des sources |
| `2b-ecrire-le-resume.md`, `2b-relire-le-resume.md` | sous-agents Opus qui écrivent, puis relisent le résumé |
| `2c-integrer-les-retours.md` | sous-agent Opus qui reporte les retours de la personne |
| `profil.json` | encadrés, légendes et avertissements des documents, seuils des contrôles |

Le reste du skill est le moteur : il vaut pour tous les profils. Le format du texte de travail, l'encadré Écart et la marque 🗣 en font partie. Aucun script ne contient un mot d'encadré d'un profil ni le nom d'une de ses consignes.

Règles :

- Un fichier donné à un sous-agent se suffit : le sous-agent ne voit pas `SKILL.md`. Un rôle, un fichier : jamais une consigne à plusieurs usages.
- Un format de fichier se décrit dans `references/formats/`, nulle part ailleurs. Le script qui lit ce fichier suit ce texte.
- Une règle dont l'oubli abîme le document (relecture complète, décisions de la personne) a aussi un refus dans un script : `phase2b/pivot/assembler_pivot.py` (pas de pivot sans relecture), `phase2a/lots/refuser_contenu_non_verifie.py` (rédaction), `dossier_du_cours/refuser_pivot_perime.py` (tout export), `pivot_du_cours/refuser_provisoire.py` (export définitif). Une consigne seule peut être sautée.
- Le texte des consignes a été réglé par l'expérience. Pour le changer, voir `recettes/modifier-une-consigne.md`.

## Scripts

```
scripts/
  N-verbe-objet.py   point d'entrée de la phase N : 0, 1, 2a, 2b, 2c ou 3
  socle/             sans connaissance du métier
  dossier_du_cours/  créer un cours, registre, chemins, fiche, exports voulus, place dans son périmètre, ce qui y est commencé ou a changé ; la migration de l'ancien rangement
  sources_du_cours/  audio, images, planches de contrôle, horodatages, fichiers reçus à garder, pour plusieurs étapes
  texte_de_travail/  un cours tel que la rédaction le lit : lots, corrections, marques et blocs du texte rédigé, profil de règles
  mise_en_forme/     présenter un texte, une personne, une origine, en HTML ou en Markdown
  pivot_du_cours/    lire pivot.json, refuser un format inconnu, ou un cours provisoire quand la version définitive est voulue
  phase0/                 Python, paquets, carte graphique
  phase1/recuperation/    audio, vidéo, sous-titres, documents ; supprimer la vidéo, si la personne ne la garde pas
  phase1/diapos/          détection, images, titres
  phase1/support/         le support projeté, à la place des captures
  phase2a/transcription/  reconnaissance vocale, reprise, ou sous-titres pris au lieu de transcrire
  phase2a/repartition/    contenu réel de chaque vidéo, cours recomposés à partir d'extraits
  phase2a/lots/           découpage en lots, refus de rédiger une vidéo dont le contenu n'est pas vérifié
  phase2b/                seconde écoute d'un passage par Whisper
  phase2b/controles/      contrôles des lots rédigés, des sources et de la liste des sources consultées
  phase2b/heures/         l'heure de chaque paragraphe : fiche pour l'agent, vérification, passages à allumer
  phase2b/pivot/          pivot.json, ses champs publics, l'état provisoire ou définitif, comparaison avec un ancien texte
  phase2c/                décisions sur les points à trancher
  phase2c/ecoute/         page d'écoute, liste des cours, paragraphes déplacés, notes, report des corrections
  phase3/diapos_exportees/ les diapos que les exports montrent, et leur titre
  phase3/markdown/        le cours rédigé, l'encadré des points ouverts, les corrections, en Markdown, pour le PDF
  phase3/cartes/          le fichier du générateur de cartes, et ses contrôles
  phase3/pdf/             HTML, notice, impression, mot de passe
  phase3/dossier/         noms et place des exports, liens vers l'audio et la vidéo, livraison ailleurs
```

Chaque dossier a un `__init__.py` vide. Sans lui, un paquet installé du même nom passerait devant.

### Point d'entrée

Un script numéroté contient son aide (la docstring), ses arguments et les appels. Aucune logique : elle est dans le dossier de sa phase. 80 lignes au plus.

- Son nom et ses options sont une interface : les consignes, la documentation et les habitudes en dépendent. Ne pas les changer sans le décider (`conception/decisions/`).
- Sa docstring est lue par `docs/generer.py`. Forme d'une ligne de commande : `N-nom.py commande <cours> [--option]`, puis au moins deux espaces, puis l'explication.
- Il n'importe jamais un autre point d'entrée.

### Qui importe, lit et écrit quoi

Les dépendances vont dans un seul sens. « Lit » et « écrit » : dans le dossier d'un cours.

| Paquet | Importe, en plus de lui-même | Lit | Écrit |
|---|---|---|---|
| `socle/` | rien | rien | rien |
| `dossier_du_cours/` | `socle` | `fiche.json`, `exports.json`, `ecoute.json` (des retours attendent-ils ?) ; la date des autres fichiers | `fiche.json`, `exports.json` |
| `sources_du_cours/` | `socle`, `dossier_du_cours` | `sources/`, `images/` | `sources/` |
| `texte_de_travail/` | `socle`, `dossier_du_cours` | la fiche, `sources/`, `travail/`, et `profil.json` dans le skill | rien |
| `mise_en_forme/` | `socle` | les images qu'on lui désigne | rien |
| `pivot_du_cours/` | `socle` | le pivot qu'on lui donne | rien |
| `phase0/` | `socle` | rien | rien |
| `phase1/` | `socle`, `dossier_du_cours`, `sources_du_cours` | la fiche, `sources/`, `images/` | `sources/`, `images/`, la durée dans la fiche |
| `phase2a/` | les mêmes, `texte_de_travail`, `mise_en_forme` | la fiche, `sources/`, `images/`, `travail/` | `travail/`, `transcription-brute.md`, la fiche ; et le dossier entier d'un cours recomposé |
| `phase2b/` | les mêmes, `pivot_du_cours`, `phase2a` | les mêmes | `pivot.json`, le logo dans `images/`. Les agents, eux, écrivent dans `travail/` |
| `phase2c/` | les mêmes, `phase2b` | les mêmes, et la date de `pivot.json` | `travail/`, et dans la fiche la relecture humaine et le passage au niveau 2 |
| `phase3/` | `socle`, `mise_en_forme`, `pivot_du_cours` | les fichiers que désigne le pivot reçu, et `credits.json` dans le skill | rien : elle écrit dans le dossier d'export |
| script `N-…` | ce que sa phase peut importer, et `dossier_du_cours` | ce que lit sa phase ; `3-…` aussi `exports.json` | ce qu'écrit sa phase ; `3-…` aussi `exports.json`, et `document.html` s'il n'y a pas de navigateur |

- Les imports exacts sont `PERMIS`, dans `tests/test_frontieres.py`. Le même test refuse qu'une phase cite les fichiers d'une autre.
- Une fonction dont deux phases ont besoin va dans un paquet partagé. Un paquet partagé de plus est une décision.
- **`phase3/` ne connaît ni la fiche, ni `exports.json`, ni `travail/`** : les scripts d'entrée `3-…` lisent les choix de la personne et les lui donnent.
- **Un cours recomposé** : la répartition écrit ses sources par `sources_du_cours/`, sans importer `phase1/`.
- `socle/` et `phase0/` n'importent que la bibliothèque standard : `0-installer-environnement.py` tourne avant que l'environnement existe.

**Une seule exception, pour la migration des anciens cours** : elle est dans `dossier_du_cours/`, et `0-migrer-cours.py` lui donne la comparaison des textes (`phase2b/pivot/comparer_texte_d_avant.py`). Elle part avec l'outil.

Les bibliothèques installées par le skill (`av`, `numpy`, `PIL`, `pypdfium2`, `pypdf`, `markdown`, `faster_whisper`, `yt_dlp`) s'importent dans la fonction qui s'en sert, jamais en tête de module. Importer un module ne doit rien coûter : `--help` et `verifier` tournent sans elles.

### Où ranger

| Quoi | Où |
|---|---|
| lire ou écrire un fichier, horodatage, nom de fichier sûr, message d'erreur | `socle/` |
| ce qu'est un cours : création, registre, extraits de vidéos | `dossier_du_cours/` |
| ses parties, ses lots, ses corrections | `texte_de_travail/` |
| où est un fichier d'un cours | `dossier_du_cours/chemins_du_cours.py`, seul à écrire ces chemins, et `references/formats/dossier-du-cours.md`. `chemins_du_cours()` refuse un cours pas encore migré |
| lire ou compléter la fiche d'un cours | `dossier_du_cours/fiche_du_cours.py` |
| une phase doit savoir si la suivante a commencé | `dossier_du_cours/avancement_du_cours.py` : elle ne lit pas le dossier de l'autre |
| garder un fichier reçu, sans en écraser un autre | `sources_du_cours/garder_fichier_origine.py` |
| l'ancien rangement (`travail/infos.json`) | `dossier_du_cours/ancien_rangement.py`, lu par la migration seulement. Aucun autre script ne le lit, même en secours |
| trouver l'audio, nommer une image de diapo, recaler des horodatages | `sources_du_cours/` |
| une marque du texte rédigé, un encadré du moteur, le découpage en blocs, la lecture du profil | `texte_de_travail/` |
| le rendu commun au PDF et à la page d'écoute, l'en-tête de `transcription-brute.md`, les noms des personnes, les parties manquantes, le titre d'une diapo, la justification d'un point, la mention de la relecture humaine | `mise_en_forme/` |
| ce que la personne veut en sortie, où c'est, où le cours se range | `dossier_du_cours/`, lu par les scripts d'entrée `3-…`, jamais par `phase3/` |
| un type de fichier exporté, son libellé, une limite de longueur | `phase3/dossier/nommer_fichiers_export.py`, seul à fabriquer un nom, et `references/formats/dossier-d-export.md` |
| écrire, copier ou lier un fichier sans jamais ouvrir l'ancien | `socle/fichiers_de_donnees.py` : un fichier exporté peut être un lien vers l'audio |
| ce qui sort de la machine, champ par champ | `phase2b/pivot/choisir_champs_publics.py`, jamais un chemin ni l'autorisation |
| ce que fait chaque niveau de relecture, et l'ordre des passes | `etapes/2b-mener-la-relecture.md`, seul : ce sont des agents qui les mènent. `dossier_du_cours/niveau_de_relecture.py` est le seul module à connaître `niveau`, sa valeur d'office et ses valeurs permises ; les workflows, qui ne peuvent pas l'importer, répètent ces valeurs. Un workflow le reçoit, ou le demande à son premier agent |
| une donnée dont un export a besoin | `phase2b/pivot/assembler_pivot.py` et `references/formats/pivot-json.md` |
| un contrôle du texte rédigé | `phase2b/controles/`, un fichier par contrôle, inscrit dans `controler_lots_rediges.py` |
| une partie du PDF | `phase3/pdf/`, un fichier par partie |
| l'encadré d'un point ouvert, ses lignes et sa place | `phase3/markdown/encadrer_points_ouverts.py`, seul ; dans le fichier des cartes, un point ouvert tient en une ligne, `phase3/cartes/noter_points_non_tranches.py` |
| quelles diapos un export montre, et leur titre | `phase3/diapos_exportees/`, seul, pour que le PDF et les cartes disent les mêmes numéros |
| le découpage d'un texte en paragraphes | `texte_de_travail/decouper_en_paragraphes.py`, seul : la page d'écoute et le pivot découpent pareil |
| l'heure d'un paragraphe | `phase2b/heures/`. Elle est notée par un agent, à part du texte (`travail/heures/`), jamais dans `NN.redige.md` |
| une ligne de parole de quelques secondes, l'heure d'un mot | `texte_de_travail/decouper_en_lignes.py` |
| la durée d'un cours, sans les blancs de l'enregistrement | `texte_de_travail/calculer_duree_du_cours.py`, seul ; `duree` reste celle de l'enregistrement |
| la taille et le poids d'une image dans le PDF | `phase3/pdf/images_du_pdf.py` ; sa place dans la page : `assets/3-pdf/placer-avant-impression.js` |
| le numéro d'une partie | `phase2b/pivot/numeroter_parties.py`, seul : les exports le lisent dans le titre |
| pourquoi un cours est provisoire | `phase2b/pivot/calculer_etat_provisoire.py` ; les exports affichent ses `raisons` sans les juger |
| une écriture qui change le cours après l'assemblage | elle doit rendre un lot, `travail/heures/NN.json`, `fiche.json`, `sources/diapos.json`, `sources-consultees.json` ou `ecoute.json` plus récent que `pivot.json`, et seulement alors : `dossier_du_cours/refuser_pivot_perime.py` |
| la description des étapes, reprise par la notice du PDF et par `docs/` | `phase3/pdf/etapes_du_skill.py` |
| les mots des encadrés, leur sens, les légendes, les seuils des contrôles | `regles/<profil>/profil.json`, lu par `texte_de_travail/profil_de_regles.py` ; Écart : `texte_de_travail/marques_du_texte.py` |
| une plateforme | `phase1/recuperation/lire_page_<plateforme>.py` ou `acces_<plateforme>.py`, et `references/plateformes/<plateforme>.md` |

Un module fait 200 lignes au plus. Au-delà, il porte deux sujets : le couper.

## Workflows

Un fichier `.js` par résultat produit : `1-titrer-diapos.js` (un agent par vidéo), `2a-repartir-cours.js` (les cours réels à proposer), `2-rediger-lots.js` (rédaction, puis relecture complète), `2b-resumer-lots.js` (écriture, puis relecture), `2b-dater-paragraphes.js` (l'heure de chaque paragraphe), `2-produire-texte-du-cours.js` (de la rédaction à l'assemblage de plusieurs cours, qui lance les trois précédents), `2c-reprendre-cours.js` (retours des cours écoutés, intégrés puis contrôlés), `3-exporter-cours.js` (PDF, dossier d'export, livraison). L'agent les lance par `scriptPath`, depuis l'étape qui les cite : un dossier `workflows/` de plugin ne serait pas trouvé quand le skill est installé par un lien.

- Le script dit qui fait quoi, avec quel modèle et dans quel ordre. Ce que fait chaque agent reste dans `regles/` ou `references/` : le script donne le chemin, il ne recopie rien.
- Il commence par `export const meta`, sans rien avant. Il n'a ni fichiers, ni shell, ni `import` : l'agent principal lui passe tout dans `args`, et le résultat dit les lots à refaire.
- Il ne peut rien demander à la personne : une étape où elle décide n'est jamais dans un workflow. `2c-reprendre-cours.js` rend les questions qui restent, et `3-exporter-cours.js` s'arrête devant un mot de passe à taper.
- Il fixe le modèle et l'effort de chaque agent. Un workflow lancé par un autre ne peut pas en lancer à son tour.
- L'outil peut manquer ou être désactivé : chaque workflow a sa voie de repli, écrite dans `references/travailler-sans-workflow.md` et nulle part ailleurs.

## Assets

```
assets/
  icones/       un fichier .svg par encadré, au nom de son `genre`
  2c-ecoute/    page d'un cours (page-ecoute.html, .css et .js, et leurs modules) et liste des cours (page-accueil.html et .css, lister-cours-a-ecouter.js)
  3-pdf/        mise-en-page.css, placer-avant-impression.js (mesures avant l'impression)
```

## Tests

`tests/test_<paquet>.py` par paquet, ou `tests/test_<phase>_<dossier>.py` par dossier d'une phase (`phase0/` et les décisions de `phase2c/` n'ont pas le leur), `tests/banc.py` pour le banc d'essai que les tests partagent (chemin des scripts, dossier durable jetable, cours d'essai), `tests/test_depot.py` pour les règles de ce fichier : tailles, noms interdits, chemins cités dans les consignes, scripts cités dans `SKILL.md` et dans `phase3/pdf/etapes_du_skill.py`, workflows cités par une étape et par leur voie de repli, profils complets, chargement de chaque point d'entrée. `tests/test_pivot_du_cours.py` compare le pivot à son format, et vérifie qu'il n'a rien de privé. `phase2b/pivot/` n'a pas d'autre fichier de tests. Trois paquets en ont plus d'un. `phase2c/ecoute/` : `test_phase2c_ecoute.py`, et `test_phase2c_ecoute_markdown.py` pour le texte corrigé remis en Markdown. `phase3/dossier/` : `test_phase3_dossier.py`, et `test_phase3_dossier_noms.py` pour les noms. `dossier_du_cours/` : `test_dossier_du_cours.py`, et pour la migration, qui partira avec l'outil, `test_dossier_du_cours_migration.py` et `test_dossier_du_cours_migration_coupee.py`, qui l'arrête à chaque geste sur le disque ; `tests/ancien_cours.py` leur fabrique un cours à l'ancien rangement.

`tests/test_frontieres.py` vérifie qui importe et cite quoi, et comment un fichier se nomme (« Qui importe, lit et écrit quoi » et « Nommer un fichier », plus haut).

Un test qui échoue dans l'un de ces deux fichiers signale une règle d'architecture rompue. Corriger le rangement, pas le test.
