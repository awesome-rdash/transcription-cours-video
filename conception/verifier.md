# Vérifier une modification du skill

À lancer depuis la racine du dépôt, avec le Python de l'environnement du skill (`<py>`) :
`~/.transcription-cours-video/venv/Scripts/python` sous Windows, `~/.transcription-cours-video/venv/bin/python` ailleurs.

## Toujours

```
<py> -m unittest discover -s tests
uvx ruff check
uvx ruff format --check
```

Les tests tournent sans réseau ni modèle. `tests/test_depot.py` et `tests/test_frontieres.py` vérifient les règles de `conception/architecture.md`.

## Rangement sans changement de comportement

`tests/temoin.py` écrit ce que le skill produit pour des cours déjà rédigés (Markdown, HTML du PDF, pivot, contrôle, données de la page d'écoute), et compare deux sorties :

```
<py> tests/temoin.py <cours>... <sortie>
<py> tests/temoin.py --comparer <référence> <sortie>
```

Écrire la référence avant de commencer. Les cours donnés ne sont pas touchés : tout se fait dans une copie temporaire. Les garder hors du dépôt : avec relecture humaine et encadrés Écart, avec des points ouverts, sans image.

## Selon ce qui a changé

| Changement | À faire |
|---|---|
| notice du PDF, icône, crédits, aide d'un script | `<py> docs/generer.py`, puis commiter `docs/index.html`. Un test signale une page périmée. |
| mise en page du PDF | `2b-assembler-pivot.py <cours d'essai>`, puis `<py> <skill>/scripts/3-exporter-pdf.py <cours d'essai>`, regarder les trois premières pages (garde, fiche technique, notice : une page chacune), le sommaire, une page avec un encadré, une avec une diapo agrandie. Aussi la fiche technique avec et sans `travail/sources-consultees.json`. Avec un point ouvert aussi : garde, bandeau de la fiche, bas de page, encadré « Pas de décision humaine prise. ». |
| noms, liens ou place des exports | `<py> <skill>/scripts/3-exporter-dossier.py <copie d'un cours>`, avec `racine` sur un dossier d'essai du même disque (`0-suivre-cours.py completer`, clé `exports`). Changer le titre, relancer `2b-assembler-pivot.py` et l'export : les anciens noms partent, l'audio du cours est intact. |
| rangement d'un cours, migration | `tests/test_dossier_du_cours_migration.py` et `tests/test_dossier_du_cours_migration_coupee.py`. Puis `<py> <skill>/scripts/0-migrer-cours.py` sur des **copies** de cours, avec `TRANSCRIPTION_COURS_MAISON` sur un dossier d'essai dont le `registre.json` ne cite que ces copies : `simuler`, `appliquer`, `verifier`, `annuler`, puis comparer à l'original. Jamais sur de vrais cours sans la demande de la personne : ils ne sont pas sous git. |
| page d'écoute | `<py> <skill>/scripts/2c-ecouter-cours.py ouvrir <cours d'essai>` : lecture, correction d'un bloc, réponse à un doute, « J'ai fini », puis `reprendre`. Puis `accueil`, avec `TRANSCRIPTION_COURS_MAISON` sur un dossier d'essai qui a son `registre.json` : ouvrir un cours, couper le serveur, relancer, retrouver l'avancement. Un cours de niveau 1 ouvert en entier passe au niveau 2, pas avec `--doutes` ni depuis `accueil`. |
| consigne (`SKILL.md`, `etapes/`, `references/`, `regles/`) | relire le fichier seul, comme l'agent qui ne connaît rien d'autre. Si elle va à un sous-agent, vérifier qu'elle se suffit. |
| workflow (`workflows/`) | `tests/test_workflows.py` le joue avec de faux agents (il demande Node). Puis le lancer pour de vrai sur une copie d'un cours d'essai, découpée en petits lots (`2a-decouper-lots.py --mots 400`). |
| comportement visible par l'utilisateur | `README.md`. |

Les cours d'essai sont dans `essais/`, jamais versionné : ce sont des contenus de tiers. Travailler sur une copie.

## Version

La même dans `.claude-plugin/plugin.json` et `<skill>/credits.json` (un test le vérifie). La monter quand le comportement ou les consignes changent.

## Ce que les tests ne couvrent pas

Une transcription réelle de bout en bout, avec Whisper et un agent de génération qui suit `SKILL.md`. Avant de publier une version qui touche au déroulé, la faire sur une vidéo courte.
