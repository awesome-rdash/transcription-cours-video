# Architecture du skill

Pour l'agent de conception. `<skill>` est `skills/transcription-cours-video/`.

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
tests/            un fichier de tests par domaine
```

## Consignes (`.md` du skill)

| Dossier | Contenu | Lu par |
|---|---|---|
| `SKILL.md` | but, « ne jamais modifier le skill », démarrer, règles jamais négociables, tableau étape, fichier, scripts | l'agent, toujours |
| `etapes/N-nom.md` | le déroulé d'une étape : commandes, ordre, ce qu'on dit à la personne | l'agent, à l'étape N |
| `references/questions.md`, `questions-des-exports.md` (ce que la personne veut en sortie), `installation.md`, `reecrire-un-cours.md`, `repartir-les-cours.md`, `plusieurs-cours.md`, `ecouter-sans-claude.md`, `migrer-les-anciens-cours.md` | un sujet annexe | l'agent, sur renvoi |
| `references/plusieurs-cours/` | une consigne par rôle de `plusieurs-cours.js`, de `reprise.js` et de `3-exporter-cours.js`, et `regles.md`, lue par tous ces rôles. Elles renvoient aux fichiers d'étape sans les recopier | le sous-agent |
| `references/agents-des-workflows/` | une consigne par rôle des workflows déjà rangés par phase : `1-titrer-diapos.js` | le sous-agent |
| `references/travailler-sans-workflow.md` | ce que chaque workflow fait, avec des sous-agents lancés à la main | l'agent, si l'outil Workflow manque |
| `references/plateformes/` | une plateforme par fichier | l'agent, selon la source |
| `references/formats/` | contrats de données : `reglages.json`, `fiche.json` (décrit dans `infos-json.md`), `sources/`, contrat entre les étapes 1 et 2 et la suite, `corrections.jsonl`, texte de travail (marques et encadrés), dossier du cours, `exports.json`, `sources-consultees.json`, et deux contrats écrits pour quelqu'un qui n'a pas le code : `pivot.json`, seul lu par les exports, et le dossier d'export | l'agent, le concepteur, et les sous-agents pour `corrections-jsonl.md` et `texte-de-travail.md` |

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
  N-verbe-objet.py   point d'entrée de l'étape N ; `3-exporter-dossier.py` porte déjà le numéro de sa phase (étapes 7 et 8)
  socle/             sans connaissance du métier
  cours/             créer un cours, registre, parties, lots, corrections
  dossier_du_cours/  les chemins d'un cours, sa fiche, ses exports voulus, sa place dans son périmètre, ce qui y est commencé ou a changé ; la migration de l'ancien rangement
  sources_du_cours/  audio, images, planches de contrôle, horodatages, fichiers reçus à garder, pour plusieurs étapes
  texte_de_travail/  un cours tel que la rédaction le lit, marques et blocs du texte rédigé
  mise_en_forme/     présenter un texte, une personne, une origine, en HTML ou en Markdown
  environnement/     étape 0 : Python, paquets, carte graphique
  recuperation/      étape 1 : audio, vidéo, sous-titres, documents
  phase1/recuperation/  supprimer la vidéo, si la personne ne la garde pas
  diapos/            étape 2 : détection, images, support projeté
  transcription/     étape 3 : reconnaissance vocale, reprise, relecture d'un passage
  repartition/       étape 3 : contenu réel de chaque vidéo, cours recomposés à partir d'extraits
  redaction/         étapes 4 à 6 : lots, contrôles, assemblage, décisions
  phase2a/transcription/  étape 3 : prendre des sous-titres au lieu de transcrire
  phase2a/lots/      étape 4 : refus de rédiger une vidéo dont le contenu n'est pas vérifié
  phase2b/pivot/     étape 5 : pivot.json, ses champs publics, l'état provisoire ou définitif, comparaison avec un ancien texte
  pivot_du_cours/    lire pivot.json, refuser un format inconnu, ou un cours provisoire quand la version définitive est voulue
  ecoute/            étape 6 : page d'écoute, liste des cours, paragraphes déplacés, notes, report des corrections
  pdf/               étape 7 : HTML, notice, impression, mot de passe
  phase3/markdown/   étapes 7 et 8 : le cours rédigé, l'encadré des points ouverts, le résumé, les corrections, en Markdown
  phase3/dossier/    étapes 7 et 8 : noms et place des exports, liens vers l'audio et la vidéo, livraison ailleurs
```

Chaque dossier a un `__init__.py` vide. Sans lui, un paquet installé du même nom (`pdf`, par exemple) passerait devant.

### Point d'entrée

Un script numéroté contient son aide (la docstring), ses arguments et les appels. Aucune logique : elle est dans le dossier du domaine. 80 lignes au plus.

- Son nom et ses options sont une interface : les consignes, la documentation et les habitudes en dépendent. Ne pas les changer sans le décider (`conception/decisions/`).
- Sa docstring est lue par `docs/generer.py`. Forme d'une ligne de commande : `N-nom.py commande <cours> [--option]`, puis au moins deux espaces, puis l'explication.
- Il n'importe jamais un autre point d'entrée.

### Couches

Un fichier n'importe que plus bas que lui :

1. `socle/` : bibliothèque standard seulement. `0-installer-environnement.py` tourne avant que l'environnement existe.
2. `dossier_du_cours/` : `socle`. Puis `cours/` : `socle`, `dossier_du_cours`.
3. paquets partagés entre domaines, sans jamais importer l'un d'eux : `mise_en_forme/` et `pivot_du_cours/` (`socle` seulement), `sources_du_cours/` (`socle`, `dossier_du_cours`), `texte_de_travail/` (`socle`, `dossier_du_cours`, `cours`).
4. domaines : tout ce qui précède, et un autre domaine dont il reprend le travail (`ecoute` lit `redaction`). Jamais de cycle. Exception : `pdf/` et `phase3/` ne lisent que `socle`, `pivot_du_cours`, `mise_en_forme`, et l'un l'autre. Un export ne connaît d'un cours que son pivot et les fichiers qu'il désigne. Une fonction dont deux domaines ont besoin va dans un paquet partagé.
5. points d'entrée.

La migration des anciens cours est dans `dossier_du_cours/` ; `0-migrer-cours.py` lui donne le registre (`cours/`) et la comparaison des textes (`phase2b/pivot/comparer_texte_d_avant.py`).

Les bibliothèques installées par le skill (`av`, `numpy`, `PIL`, `pypdfium2`, `pypdf`, `markdown`, `faster_whisper`, `yt_dlp`) s'importent dans la fonction qui s'en sert, jamais en tête de module. Importer un module ne doit rien coûter : `--help` et `verifier` tournent sans elles. `environnement/`, comme `socle/`, n'importe que la bibliothèque standard, car l'installation tourne avant que l'environnement existe.

### Où ranger

| Quoi | Où |
|---|---|
| lire ou écrire un fichier, horodatage, nom de fichier sûr, message d'erreur | `socle/` |
| ce qu'est un cours : création, registre, parties, extraits de vidéos, lots, corrections, relecture humaine | `cours/` |
| où est un fichier d'un cours | `dossier_du_cours/chemins_du_cours.py`, seul à écrire ces chemins, et `references/formats/dossier-du-cours.md`. `chemins_du_cours()` refuse un cours pas encore migré |
| lire ou compléter la fiche d'un cours | `dossier_du_cours/fiche_du_cours.py` |
| une étape doit savoir si la suivante a commencé | `dossier_du_cours/avancement_du_cours.py` : elle ne lit pas le dossier de l'autre |
| garder un fichier reçu, sans en écraser un autre | `sources_du_cours/garder_fichier_origine.py` |
| l'ancien rangement (`travail/infos.json`) | `dossier_du_cours/ancien_rangement.py`, lu par la migration seulement. Aucun autre script ne le lit, même en secours |
| trouver l'audio, nommer une image de diapo, recaler des horodatages | `sources_du_cours/` |
| une marque du texte rédigé, un encadré du moteur, le découpage en blocs, la lecture du profil | `texte_de_travail/` |
| le rendu commun au PDF et à la page d'écoute, l'en-tête des `.md`, les noms des personnes, le titre d'une diapo, la justification d'un point | `mise_en_forme/` |
| ce que la personne veut en sortie, où c'est, où le cours se range | `dossier_du_cours/`, lu par les scripts d'entrée `3-…` et `7-…`, jamais par `phase3/` ni `pdf/` |
| un type de fichier exporté, son libellé, une limite de longueur | `phase3/dossier/nommer_fichiers_export.py`, seul à fabriquer un nom, et `references/formats/dossier-d-export.md` |
| écrire, copier ou lier un fichier sans jamais ouvrir l'ancien | `socle/fichiers.py` : un fichier exporté peut être un lien vers l'audio |
| ce qui sort de la machine, champ par champ | `phase2b/pivot/choisir_champs_publics.py`, jamais un chemin ni l'autorisation |
| ce que fait chaque niveau de relecture, et l'ordre des passes | `etapes/5-relire.md`, seul : ce sont des agents qui les mènent. `dossier_du_cours/niveau_de_relecture.py` est seul à connaître `niveau`, sa valeur d'office et ses valeurs permises. Un workflow le reçoit, ou le demande à son premier agent |
| une donnée dont un export a besoin | `phase2b/pivot/assembler_pivot.py` et `references/formats/pivot-json.md` |
| un contrôle du texte rédigé | `redaction/controles/`, un fichier par contrôle, inscrit dans `ensemble.py` |
| une partie du PDF | `pdf/`, un fichier par partie |
| l'encadré d'un point ouvert, ses lignes et sa place | `phase3/markdown/encadrer_points_ouverts.py`, seul : le PDF met en page le même Markdown |
| pourquoi un cours est provisoire | `phase2b/pivot/calculer_etat_provisoire.py` ; les exports affichent ses `raisons` sans les juger |
| une écriture qui change le cours après l'assemblage | elle doit rendre un lot, `fiche.json`, `sources-consultees.json` ou `ecoute.json` plus récent que `pivot.json`, et seulement alors : `dossier_du_cours/refuser_pivot_perime.py` |
| la description des étapes, reprise par la notice du PDF et par `docs/` | `pdf/etapes.py` |
| les mots des encadrés, leur sens, les légendes, les seuils des contrôles | `regles/<profil>/profil.json`, lu par `texte_de_travail/profil_de_regles.py` ; Écart : `texte_de_travail/marques_du_texte.py` |
| une plateforme | `recuperation/<plateforme>.py` et `references/plateformes/<plateforme>.md` |

Un module fait 200 lignes au plus. Au-delà, il porte deux sujets : le couper.

## Workflows

Un fichier `.js` par résultat produit : `1-titrer-diapos.js` (étape 2, un agent par vidéo), `repartition.js` (fin de l'étape 3, les cours réels à proposer), `texte.js` (rédaction, puis relecture complète), `resume.js` (écriture, puis relecture), `plusieurs-cours.js` (étapes 4 et 5 de plusieurs cours, qui lance les deux premiers), `reprise.js` (étapes 6b et 6c des cours écoutés), `3-exporter-cours.js` (étapes 7 et 8). L'agent les lance par `scriptPath`, depuis l'étape qui les cite : un dossier `workflows/` de plugin ne serait pas trouvé quand le skill est installé par un lien.

- Le script dit qui fait quoi, avec quel modèle et dans quel ordre. Ce que fait chaque agent reste dans `regles/` ou `references/` : le script donne le chemin, il ne recopie rien.
- Il commence par `export const meta`, sans rien avant. Il n'a ni fichiers, ni shell, ni `import` : l'agent principal lui passe tout dans `args`, et le résultat dit les lots à refaire.
- Il ne peut rien demander à la personne : une étape où elle décide n'est jamais dans un workflow. `reprise.js` rend les questions qui restent, et `3-exporter-cours.js` s'arrête devant un mot de passe à taper.
- Il fixe le modèle et l'effort de chaque agent. Un workflow lancé par un autre ne peut pas en lancer à son tour.
- L'outil peut manquer ou être désactivé : chaque workflow a sa voie de repli, écrite dans `references/travailler-sans-workflow.md` et nulle part ailleurs.

## Assets

```
assets/
  icones/    un fichier .svg par encadré, au nom de son `genre`
  pdf/       document.css
  ecoute/    page d'un cours (ecoute.html, ecoute.css, modules JavaScript) et liste des cours (accueil.*)
```

## Tests

`tests/test_<domaine>.py` par domaine testé (`environnement/` n'a pas le sien), `tests/banc.py` pour le banc d'essai que les tests partagent (chemin des scripts, dossier durable jetable, cours d'essai), `tests/test_depot.py` pour les règles de ce fichier : tailles, noms interdits, chemins cités dans les consignes, scripts cités dans `SKILL.md` et dans `pdf/etapes.py`, workflows cités par une étape et par leur voie de repli, profils complets, chargement de chaque point d'entrée. `tests/test_pivot_du_cours.py` compare le pivot à son format, et vérifie qu'il n'a rien de privé. Les exports ont un fichier de tests par sujet : `test_noms_des_exports.py`, `test_dossier_d_export.py`, `test_livraison.py`, `test_exports_voulus.py`, `test_pivot_perime.py`, `test_points_ouverts.py`. La migration en a deux, `test_migration.py` et `test_migration_coupee.py`, qui l'arrête à chaque geste sur le disque ; `tests/ancien_cours.py` leur fabrique un cours à l'ancien rangement.

`tests/test_frontieres.py` vérifie qui importe quoi et comment un fichier se nomme. Il applique déjà la règle visée par `conception/plans/2026-12-25-refactor-trois-phases.md` (sections 3.1 et 3.4), plus stricte que les couches ci-dessus : ce qui l'enfreint encore est dans ses listes d'exceptions, sous le lot qui le retire. Ne pas y ajouter un lien nouveau.

Un test qui échoue dans l'un de ces deux fichiers signale une règle d'architecture rompue. Corriger le rangement, pas le test.
