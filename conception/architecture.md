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
| `references/questions.md`, `installation.md`, `reecrire-un-cours.md`, `repartir-les-cours.md`, `plusieurs-cours.md`, `ecouter-sans-claude.md` | un sujet annexe | l'agent, sur renvoi |
| `references/plusieurs-cours/` | une consigne par rôle de `plusieurs-cours.js` et de `reprise.js`, et `regles.md`, lue par tous ces rôles. Elles renvoient aux fichiers d'étape sans les recopier | le sous-agent |
| `references/travailler-sans-workflow.md` | ce que chaque workflow fait, avec des sous-agents lancés à la main | l'agent, si l'outil Workflow manque |
| `references/plateformes/` | une plateforme par fichier | l'agent, selon la source |
| `references/formats/` | contrats de données : `reglages.json`, `infos.json`, `corrections.jsonl`, texte de travail (marques et encadrés), dossier du cours, et `pivot.json`, le contrat avec les exports, écrit pour quelqu'un qui n'a pas le code | l'agent, le concepteur, et les sous-agents pour `corrections-jsonl.md` et `texte-de-travail.md` |

### Les règles d'écriture : `regles/<profil>/`

Les étapes et les workflows écrivent `<regles>` pour ce dossier (défini dans `SKILL.md`). Le champ `profil` d'`infos.json` le choisit, `cours-ifsi` par défaut. Chaque profil a un fichier par rôle et un `profil.json` : un test le vérifie.

| Fichier | Rôle |
|---|---|
| `2a-reperer-les-cours.md` | sous-agent Opus qui compare les vidéos d'un enseignement à leur titre, sans rien écrire |
| `2a-rediger-1-situer.md` à `2a-rediger-4-se-relire.md` | sous-agent Sonnet qui rédige un lot, à lire en entier, dans l'ordre |
| `2b-relire-le-texte.md` | sous-agent Opus qui relit le texte et corrige les fautes de rédaction |
| `2b-verifier-dans-des-sources.md` | qui vérifie les doutes et les termes dans des sources |
| `2b-ecrire-le-resume.md`, `2b-relire-le-resume.md` | sous-agents Opus qui écrivent, puis relisent le résumé |
| `2c-integrer-les-retours.md` | sous-agent Opus qui reporte les retours de la personne |
| `profil.json` | encadrés, légendes et avertissements des documents, seuils des contrôles |

Le reste du skill est le moteur : il vaut pour tous les profils. Le format du texte de travail, les encadrés Doute et Écart et la marque 🗣 en font partie. Aucun script ne contient un mot d'encadré d'un profil ni le nom d'une de ses consignes.

Règles :

- Un fichier donné à un sous-agent se suffit : le sous-agent ne voit pas `SKILL.md`. Un rôle, un fichier : jamais une consigne à plusieurs usages.
- Un format de fichier se décrit dans `references/formats/`, nulle part ailleurs. Le script qui lit ce fichier suit ce texte.
- Une règle dont l'oubli abîme le document (relecture complète, décisions de la personne) a aussi un refus dans un script : `scripts/cours/verrous.py`. Une consigne seule peut être sautée.
- Le texte des consignes a été réglé par l'expérience. Pour le changer, voir `recettes/modifier-une-consigne.md`.

## Scripts

```
scripts/
  N-verbe-objet.py   point d'entrée de l'étape N
  socle/             sans connaissance du métier
  cours/             le dossier d'un cours, lu par tous les domaines
  sources_du_cours/  audio, images, planches de contrôle, horodatages, pour plusieurs étapes
  texte_de_travail/  marques et blocs du texte rédigé
  mise_en_forme/     présenter un texte, une personne, une origine, en HTML ou en Markdown
  environnement/     étape 0 : Python, paquets, carte graphique
  recuperation/      étape 1 : audio, vidéo, sous-titres, documents
  diapos/            étape 2 : détection, images, support projeté
  transcription/     étape 3 : reconnaissance vocale, reprise, relecture d'un passage
  repartition/       étape 3 : contenu réel de chaque vidéo, cours recomposés à partir d'extraits
  redaction/         étapes 4 à 6 : lots, contrôles, assemblage, décisions
  phase2b/pivot/     étape 5 : pivot.json, ses champs publics, l'état provisoire ou définitif
  pivot_du_cours/    lire pivot.json, refuser un format inconnu
  ecoute/            étape 6 : page d'écoute, liste des cours, paragraphes déplacés, notes, report des corrections
  pdf/               étape 7 : HTML, notice, impression, mot de passe
  livraison/         étape 8 : copie des fichiers finaux, nettoyage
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
2. `cours/` : `socle`.
3. paquets partagés entre domaines, sans jamais importer l'un d'eux : `sources_du_cours/` et `mise_en_forme/` (`socle` seulement), `texte_de_travail/` (`socle`, `cours`), `pivot_du_cours/` (`socle` seulement). `cours/fiche_technique.py` lit encore `phase2b/pivot/`, jusqu'au lot E du plan.
4. domaines : tout ce qui précède, et un autre domaine dont il reprend le travail (`pdf` lit `redaction`). Jamais de cycle. Une fonction dont deux domaines ont besoin va dans un paquet partagé.
5. points d'entrée.

Les bibliothèques installées par le skill (`av`, `numpy`, `PIL`, `pypdfium2`, `pypdf`, `markdown`, `faster_whisper`, `yt_dlp`) s'importent dans la fonction qui s'en sert, jamais en tête de module. Importer un module ne doit rien coûter : `--help` et `verifier` tournent sans elles. `environnement/`, comme `socle/`, n'importe que la bibliothèque standard, car l'installation tourne avant que l'environnement existe.

### Où ranger

| Quoi | Où |
|---|---|
| lire ou écrire un fichier, horodatage, nom de fichier sûr, message d'erreur | `socle/` |
| ce qu'est un cours : dossier, parties, extraits de vidéos, lots, corrections, relecture humaine, refus, registre | `cours/` |
| trouver l'audio, nommer une image de diapo, recaler des horodatages | `sources_du_cours/` |
| une marque du texte rédigé, un encadré du moteur, le découpage en blocs, la lecture du profil | `texte_de_travail/` |
| le rendu commun au PDF et à la page d'écoute, l'en-tête des `.md`, les noms des personnes | `mise_en_forme/` |
| ce qui sort de la machine, champ par champ | `phase2b/pivot/choisir_champs_publics.py`, jamais un chemin ni l'autorisation |
| une donnée dont un export a besoin | `phase2b/pivot/assembler_pivot.py` et `references/formats/pivot-json.md` |
| un contrôle du texte rédigé | `redaction/controles/`, un fichier par contrôle, inscrit dans `ensemble.py` |
| une partie du PDF | `pdf/`, un fichier par partie |
| la description des étapes, reprise par la notice du PDF et par `docs/` | `pdf/etapes.py` |
| les mots des encadrés, leur sens, les légendes, les seuils des contrôles | `regles/<profil>/profil.json`, lu par `texte_de_travail/profil_de_regles.py` ; Doute et Écart : `texte_de_travail/marques_du_texte.py` |
| une plateforme | `recuperation/<plateforme>.py` et `references/plateformes/<plateforme>.md` |

Un module fait 200 lignes au plus. Au-delà, il porte deux sujets : le couper.

## Workflows

Un fichier `.js` par résultat produit : `repartition.js` (fin de l'étape 3, les cours réels à proposer), `texte.js` (rédaction, puis relecture complète), `resume.js` (écriture, puis relecture), `plusieurs-cours.js` (étapes 4 et 5 de plusieurs cours, qui lance les deux premiers), `reprise.js` (étapes 6b à 8 des cours écoutés). L'agent les lance par `scriptPath`, depuis l'étape qui les cite : un dossier `workflows/` de plugin ne serait pas trouvé quand le skill est installé par un lien.

- Le script dit qui fait quoi, avec quel modèle et dans quel ordre. Ce que fait chaque agent reste dans `regles/` ou `references/` : le script donne le chemin, il ne recopie rien.
- Il commence par `export const meta`, sans rien avant. Il n'a ni fichiers, ni shell, ni `import` : l'agent principal lui passe tout dans `args`, et le résultat dit les lots à refaire.
- Il ne peut rien demander à la personne : une étape où elle décide n'est jamais dans un workflow, et `reprise.js` s'arrête dès qu'une question reste.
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

`tests/test_<domaine>.py` par domaine testé (`environnement/` n'a pas le sien), `tests/banc.py` pour le banc d'essai que les tests partagent (chemin des scripts, dossier durable jetable, cours d'essai), `tests/test_depot.py` pour les règles de ce fichier : tailles, noms interdits, chemins cités dans les consignes, scripts cités dans `SKILL.md` et dans `pdf/etapes.py`, workflows cités par une étape et par leur voie de repli, profils complets, chargement de chaque point d'entrée. `tests/test_pivot_du_cours.py` compare le pivot à son format, et vérifie qu'il n'a rien de privé.

`tests/test_frontieres.py` vérifie qui importe quoi et comment un fichier se nomme. Il applique déjà la règle visée par `conception/plans/2026-12-25-refactor-trois-phases.md` (sections 3.1 et 3.4), plus stricte que les couches ci-dessus : ce qui l'enfreint encore est dans ses listes d'exceptions, sous le lot qui le retire. Ne pas y ajouter un lien nouveau.

Un test qui échoue dans l'un de ces deux fichiers signale une règle d'architecture rompue. Corriger le rangement, pas le test.
