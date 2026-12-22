# transcription-cours-video

Skill Claude Code qui transcrit un cours vidéo **en local** et en tire un texte rédigé avec les images des diapos, un résumé, la liste des corrections et un PDF.

Sources : fichier vidéo ou audio, YouTube, Panopto (aussi depuis Moodle), autres plateformes au flux lisible.

## Installer

Il faut Claude Code et Python 3.10 ou plus.

```
/plugin marketplace add awesome-rdash/transcription-cours-video
/plugin install transcription-cours-video@transcription-cours-video
```

Au premier lancement, le skill propose d'installer son environnement Python dans `~/.transcription-cours-video/`, avec tes réglages et la liste des cours déjà faits. Il ne demande rien d'autre au système : pas de `ffmpeg`, et la carte graphique est facultative.

Ensuite, dans Claude Code : « Transcris ce cours : <lien ou fichier> ».

## Ce qui sort de ta machine

L'audio n'en sort pas. Le texte transcrit et les images des diapos sont lus par Claude pour corriger et rédiger, donc envoyés à Anthropic. Vérifie que l'accord de l'enseignant le permet.

## Développer

`installer.ps1` lie ce dépôt à `~/.claude/skills`. Tests, sans réseau ni modèle :

```
~/.transcription-cours-video/venv/Scripts/python -m unittest discover -s tests      (Windows)
~/.transcription-cours-video/venv/bin/python -m unittest discover -s tests          (macOS, Linux)
```

La version est dans `.claude-plugin/plugin.json` et `skills/transcription-cours-video/credits.json`. Les crédits affichés dans le PDF (auteur, dépôt, lien de don) sont dans ce second fichier.

Licence MIT, pour l'outil seulement : les cours restent à leurs auteurs.
