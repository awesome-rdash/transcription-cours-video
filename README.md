# transcription-cours-video

Skill Claude Code qui transcrit **en local** un cours, une conférence, une formation ou toute vidéo parlée, et en tire un texte rédigé avec les images des diapos, un résumé, la liste des corrections et, si tu le veux, un PDF.

Toutes les questions (vidéos à faire, droits, dossiers, PDF ou non…) sont posées en une fois, avant de commencer.

Prévois deux emplacements, qui peuvent être le même :

- **fichiers de travail** : tout le dossier du cours, de préférence en local, hors Google Drive ou OneDrive ;
- **fichiers finaux** : une copie du texte rédigé, avec ses images, et du PDF. Le PDF peut aussi y aller seul.

Tu peux fixer une règle par type de contenu, par exemple « mes cours de la fac : toujours ici, dans le dossier du semestre et de l'UE ». Dis-le à Claude, il la garde dans tes réglages et ne repose plus la question.

Le PDF est facultatif. Il n'est produit qu'une fois les passages douteux présentés à la personne qui le génère ; un doute qui subsiste y est signalé par une icône. Avant cela, Opus relit tout le texte contre la transcription et les diapos. Il peut être protégé par un mot de passe. L'essentiel y est en gras, et les mises en garde, points importants et points à retenir sont dans des encadrés avec une icône. La dernière page est une notice : les étapes, qui les fait (ordinateur, IA, humain), et ce qui s'est passé pour ce document. Il est livré sous un nom lisible, par exemple `S3 - UE 2.11 - CM 4 - Médicaments du tube digestif.pdf`.

Deux modes, au choix :

- **rapide**, par défaut : modèle `large-v3-turbo` ; les doutes sont vérifiés avec les diapos et les documents que tu fournis ;
- **complet** : modèle `large-v3`, plus lent (3,1 Go) ; les doutes sont aussi cherchés dans des sources externes fiables (collèges d'enseignants de médecine, HAS…), listées en page 2 du PDF. C'est toujours toi qui tranches.

Sources : fichier vidéo ou audio, YouTube, Panopto (aussi depuis Moodle), autres plateformes au flux lisible.

## Installer

Il faut Claude Code (terminal, ou onglet Code de l'application de bureau) et Python 3.10 ou plus. Le skill ne marche pas en entier dans Claude classique (site, mobile) : ses scripts ont besoin de ta machine pour transcrire, lire les plateformes et suivre les cours faits.

```
/plugin marketplace add awesome-rdash/transcription-cours-video
/plugin install transcription-cours-video@transcription-cours-video
```

Au premier lancement, le skill propose d'installer son environnement Python dans `~/.transcription-cours-video/`, avec tes réglages et la liste des vidéos déjà faites. Il ne demande rien d'autre au système : pas de `ffmpeg`, et la carte graphique est facultative.

Si tu as le fichier des diapos projetées, donne-le : ses pages remplacent les captures de la vidéo, bien plus nettes. PDF de préférence ; un PPTX demande LibreOffice.

Ensuite, dans Claude Code : « Transcris cette vidéo : <lien ou fichier> ».

## Ce qui sort de ta machine

L'audio n'en sort pas. Le texte transcrit et les images des diapos sont lus par Claude pour corriger et rédiger, donc envoyés à Anthropic. Vérifie que l'accord de l'intervenant le permet. Le mode complet envoie aussi quelques termes à un moteur de recherche, sans nom ni extrait du cours.

## Développer

`installer.ps1` lie ce dépôt à `~/.claude/skills`. Tests, sans réseau ni modèle :

```
~/.transcription-cours-video/venv/Scripts/python -m unittest discover -s tests      (Windows)
~/.transcription-cours-video/venv/bin/python -m unittest discover -s tests          (macOS, Linux)
```

Les scripts portent le numéro de leur étape dans `SKILL.md` ; ceux sans numéro sont partagés.

Style, réglé dans `ruff.toml` (avec [uv](https://docs.astral.sh/uv/)) :

```
uvx ruff check
uvx ruff format
```

La version est dans `.claude-plugin/plugin.json` et `skills/transcription-cours-video/credits.json`. Les crédits affichés dans le PDF (auteur, dépôt, lien de don) sont dans ce second fichier.

Licence MIT, pour l'outil seulement : les cours restent à leurs auteurs.
