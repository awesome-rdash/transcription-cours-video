# transcription-cours-video

Skill Claude Code qui transcrit **en local** un cours, une conférence, une formation ou toute vidéo parlée, et en tire un texte rédigé avec les images des diapos, un résumé, la liste des corrections et, si tu le veux, un PDF.

Toutes les questions (vidéos à faire, droits, dossier, PDF ou non…) sont posées en une fois, avant de commencer.

Le PDF est facultatif. Il n'est produit qu'une fois les passages douteux tranchés par la personne qui le génère. Il peut être protégé par un mot de passe.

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

L'audio n'en sort pas. Le texte transcrit et les images des diapos sont lus par Claude pour corriger et rédiger, donc envoyés à Anthropic. Vérifie que l'accord de l'intervenant le permet.

## Développer

`installer.ps1` lie ce dépôt à `~/.claude/skills`. Tests, sans réseau ni modèle :

```
~/.transcription-cours-video/venv/Scripts/python -m unittest discover -s tests      (Windows)
~/.transcription-cours-video/venv/bin/python -m unittest discover -s tests          (macOS, Linux)
```

La version est dans `.claude-plugin/plugin.json` et `skills/transcription-cours-video/credits.json`. Les crédits affichés dans le PDF (auteur, dépôt, lien de don) sont dans ce second fichier.

Licence MIT, pour l'outil seulement : les cours restent à leurs auteurs.
