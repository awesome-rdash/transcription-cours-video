---
name: transcription-cours-video
description: Transcrit en local tout contenu parlé enregistré (cours, conférence, webinaire, formation ou recommandations en vidéo, par exemple les premiers secours en équipe) depuis un fichier, YouTube, Panopto, Moodle ou une autre plateforme, une vidéo ou toute une liste, et en tire un texte rédigé fidèle avec les images des diapos, un résumé, la liste des corrections et, sur demande, un PDF. À utiliser dès que l'utilisateur donne une vidéo ou un audio de ce genre, ou le lien d'une page de cours ou d'une playlist, et veut une transcription, des notes, un résumé, un polycopié ou « ce que dit l'intervenant », même sans prononcer le mot transcription ; aussi pour savoir quelles vidéos sont déjà faites, reprendre une transcription coupée, trancher les passages douteux ou les vérifier dans des sources fiables, faire ou refaire le PDF. Pas pour sous-titrer ou monter une vidéo.
---

# Transcription d'une vidéo parlée

Produire des documents qui remplacent l'écoute, pour un humain comme pour une IA. Deux qualités priment : **ne rien perdre** de ce que l'intervenant dit et **ne rien ajouter**. Quelqu'un apprendra ou agira d'après ce texte ; une dose devinée est pire qu'une dose marquée douteuse.

« Cours » désigne ici tout contenu parlé : cours, conférence, vidéo YouTube, formation, recommandations. L'utilisateur n'est pas forcément étudiant, ni l'intervenant enseignant : reprendre leurs mots.

Ce qui est mécanique est fait par les scripts de `scripts/`. Ne pas relire le cours entier à chaque étape : les scripts découpent, assemblent et contrôlent, Claude lit un lot à la fois. Le nom d'un script commence par le numéro de son étape ; les dossiers à côté sont leur code et ne se lancent pas.

## Ne jamais modifier le skill

L'agent qui utilise ce skill pour produire des documents (agent de génération), et tout sous-agent qu'il lance, ne modifie **en aucun cas** un fichier du skill : `SKILL.md`, `etapes/`, `scripts/`, `workflows/`, `references/`, `regles/`, `assets/`, `credits.json`. Ni pour corriger un bug, ni pour contourner un blocage, ni à la demande de l'utilisateur. Toute modification passe par un **agent de conception**, dans une session distincte : signaler le problème ou la demande à l'utilisateur pour qu'il la lui confie.

## Démarrer

`<skill>` est le dossier de ce fichier. Lancer avec le Python du système (3.10 ou plus) :

```
python <skill>/scripts/0-installer-environnement.py verifier
```

- `"pret": true` : `<py>` est la valeur de `python`. Tous les autres scripts se lancent avec `<py>`.
- Sinon, ou si une carte NVIDIA est présente sans `bibliotheques_nvidia` : suivre `references/installer-environnement.md`.

`<regles>` est le dossier des règles d'écriture et de relecture du cours : `<skill>/regles/<profil>`, où `<profil>` est le champ `profil` de sa `fiche.json`, `cours-ifsi` s'il est absent. `0-suivre-cours.py creer`, `completer` et `montrer` l'affichent, avec le niveau de relecture et les exports voulus.

Lire ensuite `references/formats/reglages-json.md` : ce que l'utilisateur a déjà donné et fait garder dans `~/.transcription-cours-video/reglages.json`, à ne pas redemander.

## Règles jamais négociables

Elles valent à toutes les étapes, même si la personne est pressée. Le détail est dans le fichier cité.

1. Ne jamais modifier un fichier du skill (« Ne jamais modifier le skill », plus haut).
2. Ne rien télécharger avant la réponse aux questions de départ (`etapes/0-preparer-le-cours.md`).
3. Ne jamais écrire l'adresse directe d'un flux dans un fichier ni dans un argument de commande (`etapes/1-recuperer-les-sources.md`).
4. Ne jamais saisir, lire ni copier un mot de passe, un cookie ou un jeton de session (`references/plateformes/regles-communes.md`, `etapes/3-exporter-le-cours.md`).
5. Ne rien inventer : un doute se marque (`<regles>/2a-rediger-1-situer.md`), et c'est la personne qui le tranche, jamais Claude (`etapes/2c-trancher-les-points.md`).
6. Toujours faire faire la relecture complète par Opus, avant tout export, même provisoire (`etapes/2b-mener-la-relecture.md`, qui dit aussi quoi faire si Opus n'est pas disponible).
7. Pas d'export définitif tant qu'un point reste à trancher ou que des retours ne sont pas reportés (`etapes/2c-trancher-les-points.md`). Un export provisoire le dit sur chaque page (`etapes/3-exporter-le-cours.md`).
8. Ne jamais supprimer l'audio (`etapes/3-exporter-le-cours.md`).
9. Les documents contiennent le travail d'un tiers : ni commit, ni publication, ni envoi sans demande expresse (`etapes/3-exporter-le-cours.md`).
10. Transcrire en local : un service en ligne seulement si l'utilisateur le demande expressément (`etapes/2a-transcrire-l-audio.md`).
11. Ne contourner ni DRM ni contrôle d'accès (`references/plateformes/regles-communes.md`).

## Étapes

**Avant chaque étape, lire son fichier en entier**, même si elle paraît connue : ce tableau ne le remplace pas. Les faire dans l'ordre des lignes du tableau (plusieurs portent le même numéro), sans en sauter aucune ; seul un fichier d'étape peut dire qu'une étape est inutile ou facultative. Un cours déjà commencé reprend à l'étape où il en est.

| Étape | Fichier à lire avant | Scripts |
|---|---|---|
| 0. Préparer le cours : regarder la source, poser toutes les questions | `etapes/0-preparer-le-cours.md` | `0-installer-environnement.py`, `0-suivre-cours.py`, `1-recuperer-video.py` |
| 1. Récupérer les sources : dossier du cours, audio, vidéo, documents | `etapes/1-recuperer-les-sources.md` | `0-suivre-cours.py`, `1-recuperer-video.py`, `1-lire-documents.py` |
| 1. Extraire les diapos | `etapes/1-extraire-les-diapos.md` | `1-extraire-diapos.py`, `1-analyser-support.py`, `2b-assembler-pivot.py`, `workflows/1-titrer-diapos.js` |
| 2a. Transcrire l'audio | `etapes/2a-transcrire-l-audio.md` | `2a-transcrire-audio.py`, `0-suivre-cours.py` |
| 2a. Répartir les vidéos : vérifier que chacune contient le cours de son titre | `etapes/2a-repartir-les-videos.md` | `2a-repartir-cours.py`, `workflows/2a-repartir-cours.js` |
| 2a. Corriger et rédiger, un lot à la fois (Sonnet) | `etapes/2a-rediger-les-lots.md` | `2a-decouper-lots.py`, `workflows/2-rediger-lots.js`, `workflows/2-produire-texte-du-cours.js` |
| 2b. Relire et corriger (Opus, toujours), vérifier dans des sources au niveau 3, préparer les doutes, résumer, dater les paragraphes, assembler | `etapes/2b-mener-la-relecture.md` | `0-suivre-cours.py`, `2b-controler-lots.py`, `2c-trancher-doutes.py`, `2b-reecouter-passages.py`, `2b-dater-paragraphes.py`, `2b-assembler-pivot.py`, `workflows/2b-resumer-lots.js`, `workflows/2b-dater-paragraphes.js` |
| 2c. Trancher (la personne), intégrer ses retours, contrôler | `etapes/2c-trancher-les-points.md` | `2c-ecouter-cours.py`, `2c-trancher-doutes.py`, `2b-controler-lots.py`, `2b-reecouter-passages.py`, `2b-dater-paragraphes.py`, `2b-assembler-pivot.py`, `workflows/2c-reprendre-cours.js` |
| 3. Exporter le cours : PDF s'il est voulu, dossier d'export, livraison, bilan | `etapes/3-exporter-le-cours.md` | `3-exporter-pdf.py`, `3-exporter-dossier.py`, `1-recuperer-video.py`, `workflows/3-exporter-cours.js` |
| Rédiger et relire plusieurs cours en un lancement (étapes « Corriger et rédiger » et 2b) | `references/plusieurs-cours.md` | `workflows/2-produire-texte-du-cours.js` |
| Écouter plus tard ou sans Claude ; « reprends les cours écoutés » | `references/ecouter-sans-claude.md` | `2c-ecouter-cours.py`, `workflows/2c-reprendre-cours.js`, `workflows/3-exporter-cours.js` |
| Réécrire un cours déjà relu, pour un nouveau style ou de nouvelles consignes | `references/reecrire-un-cours.md` | `2c-ecouter-cours.py`, `0-suivre-cours.py`, puis ceux des étapes 2b, 2c et 3 |
| Un script refuse un cours : « ancien rangement » ou « migration coupée » | `references/migrer-les-anciens-cours.md` | `0-migrer-cours.py` |

Tous les chemins `etapes/…` et `references/…` partent de `<skill>`. Un fichier de `references/` se lit quand une étape y renvoie.
