---
name: transcription-cours-video
description: Transcrit en local un cours vidéo ou audio (fichier, Panopto, Moodle, YouTube ou autre plateforme, une vidéo ou toute une liste) et en tire un texte rédigé fidèle avec les images des diapos, un résumé, la liste des corrections et un PDF. À utiliser dès que l'utilisateur donne un cours, une conférence, un amphi ou un webinaire enregistré, ou le lien d'une page de cours, et veut une transcription, des notes, un résumé, un polycopié ou « ce que dit le prof », même sans prononcer le mot transcription ; aussi pour savoir quels cours sont déjà faits, reprendre une transcription coupée ou refaire le PDF. Pas pour sous-titrer ou monter une vidéo.
---

# Transcription d'un cours vidéo

Produire des documents qui remplacent l'écoute du cours, pour un humain comme pour une IA. Deux qualités priment : **ne rien perdre** de ce que l'enseignant dit et **ne rien ajouter**. Un étudiant révisera dessus ; une dose devinée est pire qu'une dose marquée douteuse.

Ce qui est mécanique est fait par les scripts de `scripts/`. Ne pas relire le cours entier à chaque étape : les scripts découpent, assemblent et contrôlent, Claude lit un lot à la fois.

## Démarrer

`<skill>` est le dossier de ce fichier. Lancer avec le Python du système (3.10 ou plus) :

```
python <skill>/scripts/environnement.py verifier
```

- `"pret": true` : `<py>` est la valeur de `python`. Tous les autres scripts se lancent avec `<py>`.
- Sinon, dire ce qui sera installé (environnement Python dans `~/.transcription-cours-video/`, environ 500 Mo, puis un modèle d'environ 1,6 Go au premier usage), **attendre l'accord**, puis `environnement.py installer`.
- Carte NVIDIA présente sans `bibliotheques_nvidia` : proposer `installer --nvidia` (plus de 1 Go). Facultatif, le processeur suffit. Une fois installé, comparer avec `transcrire.py tester --appareil cpu` puis `cuda`, et garder le plus rapide dans les réglages.

`~/.transcription-cours-video/reglages.json` garde ce qui est propre à l'utilisateur, pour ne pas le redemander. Tout est facultatif : `etudiant`, `organisme`, `logo` (chemin d'une image), `diplome`, `annee_etude`, `annee_universitaire`, `semestre`, `dossier` (enregistrement par défaut), `appareil` (`cpu` ou `cuda`), `coeurs`, `lots`. Y écrire seulement ce que l'utilisateur a donné et accepté de garder.

## 1. Cadrer

Demander en une seule fois ce qui n'est pas déjà dit ou dans les réglages :

- **Source** : fichier, page de cours, vidéo ou playlist.
- **Ressource associée**, facultative : PDF, PPTX, notes, glossaire. Elle améliore nettement les termes techniques.
- **Dossier d'enregistrement.**
- **Droits** : a-t-il l'accord de l'enseignant ou de la plateforme, et à quelles conditions ? Noter la réponse telle quelle (`accord`, `partage`) et la respecter. Dire que l'audio est transcrit sur sa machine, mais que **le texte et les images des diapos sont lus par Claude, donc envoyés à Anthropic** : un accord « rien ne sort de chez toi » ne couvre pas cela.
- **Audio et vidéo** : garder ou supprimer à la fin.
- **PDF** : protégé par un mot de passe ou non.
- **Page de garde** : enseignant, auteurs du support, établissement, diplôme, année, semestre, UE, type et numéro de séance. Lire d'abord la page du cours et la première page de la ressource, puis demander seulement ce qui manque. Une information inconnue reste vide, sa ligne disparaît ; ne jamais la deviner.

Plateforme avec compte : prévenir que l'adresse du flux audio passera par la conversation (elle peut s'ouvrir sans connexion). Si l'utilisateur ne le veut pas, suivre « Presse-papiers » dans `references/plateformes.md`.

## 2. Lister et valider le périmètre

Lire `references/plateformes.md` pour toute source en ligne. Puis afficher la liste avec l'état de chaque cours :

```
<py> <skill>/scripts/recuperer.py lister <playlist YouTube | dossier> | <py> <skill>/scripts/cours.py lister
```

Pour une plateforme lue dans le navigateur, donner à `cours.py lister` un tableau JSON `[{"titre", "date", "duree" (secondes), "lien"}]` sur l'entrée standard. Recopier le tableau obtenu dans la réponse : ✅ fait, 🟠 commencé, 🔴 pas encore fait.

S'il y a plusieurs vidéos, **demander lesquelles faire**, même si l'utilisateur a donné le lien de tout le cours. Annoncer ensuite la durée totale, le temps de calcul (environ 27 min par heure de cours sur un processeur courant, avant le test) et la place (environ 50 Mo par heure d'audio, 300 Mo à 1 Go par heure de vidéo). **Ne rien télécharger avant l'accord.**

## 3. Récupérer

Un dossier par cours. Les informations connues vont sur l'entrée standard :

```
<py> <skill>/scripts/cours.py creer <dossier d'enregistrement> <<'FIN'
{"titre": "", "lien": "", "date_video": "AAAA-MM-JJ", "intervenant": "", "auteurs_support": [], "organisme": "",
 "diplome": "", "annee_etude": "", "annee_universitaire": "", "semestre": "", "ue_numero": "", "ue_nom": "",
 "type_seance": "CM", "numero_seance": "", "ressource": "nom et version", "accord": "", "partage": "", "etudiant": ""}
FIN
```

Omettre les champs vides. `fichier` remplace `lien` pour un fichier local. `cours.py completer <cours>` ajoute ou corrige ensuite.

**Des sous-titres existent déjà ?** Le signaler et proposer de partir d'eux : `recuperer.py sous-titres <cours> <fichier|url>`. Fournis par l'auteur, ils valent souvent mieux que Whisper ; automatiques, ils sont plutôt moins bons. L'étape 4 est alors inutile.

```
<py> <skill>/scripts/recuperer.py audio <cours> <source>
<py> <skill>/scripts/recuperer.py video <cours> <source>      # inutile pour un fichier local
<py> <skill>/scripts/ressource.py <cours> <fichiers associés>  # texte page par page dans travail/ressource.md
```

Ne jamais écrire l'adresse directe d'un flux dans un fichier ni dans un argument de commande : la passer sur l'entrée standard avec `-` comme source. Seul le lien de la page est gardé.

**Images des diapos** :

- horodatages fournis par la plateforme : `diapos.py horodatages <cours> [vidéo]`, liste `[{"t", "titre", "texte"}]` sur l'entrée standard ;
- sinon : `diapos.py detecter <cours> <vidéo>`. Trop ou trop peu de diapos : relancer avec un autre `--seuil` (plus bas, plus de diapos).

Lire ensuite les planches `travail/planche-NN.png` (neuf diapos par image) et donner les titres manquants : `diapos.py titrer <cours>` avec `{"3": "Titre court", "7": null}`. `null` retire ce qui n'est pas une diapo (caméra, bureau, doublon). Titres courts, repris de la diapo. À finir avant l'étape 5, car les numéros sont ensuite figés.

## 4. Transcrire

Toujours en local. Un service en ligne seulement si l'utilisateur le demande expressément.

Choisir dans la ressource et les titres des diapos 20 à 60 termes techniques et noms propres (pas de mots courants, la place est limitée) :

```
<py> <skill>/scripts/transcrire.py tester <cours> --langue fr --mots "terme, nom propre, ..."
```

Montrer l'extrait et la durée estimée, puis demander le feu vert. Lancer en tâche de fond, avec les mêmes options :

```
<py> <skill>/scripts/transcrire.py lancer <cours> --langue fr --mots "..."
```

Après une coupure, relancer la même commande : elle repart du dernier passage écrit. Ne pas modifier `travail/segments.jsonl`.

## 5. Corriger et rédiger, un lot à la fois

```
<py> <skill>/scripts/parties.py decouper <cours>
```

écrit `transcription-brute.md` et des lots `travail/lots/NN.md` (diapos, texte de la diapo s'il est connu, passages horodatés). Lire `references/redaction.md`, puis pour chaque lot écrire `NN.redige.md`, `NN.resume.md` et `NN.corrections.jsonl`.

Pour garder le même plan partout, décider d'abord des grandes parties (`##`) à partir des titres de `travail/diapos.json`. Au-delà de trois lots, et si des sous-agents sont disponibles, en confier un par lot, trois à la fois au plus. Donner à chacun : le chemin du lot, `references/redaction.md`, la liste des grandes parties avec leurs diapos, les termes du cours, `travail/ressource.md`. Son texte revient dans les fichiers, pas dans la conversation.

## 6. Assembler et vérifier

```
<py> <skill>/scripts/cours.py completer <cours>      # {"redaction_modele": "...", "redaction_effort": "...", "manques": ["12:00-13:30 inaudible"]}
<py> <skill>/scripts/parties.py controler <cours>
<py> <skill>/scripts/parties.py assembler <cours>
<py> <skill>/scripts/parties.py echantillon <cours>
```

- `redaction_modele` : le modèle qui a rédigé. `redaction_effort` : seulement si l'utilisateur ou la session l'indique.
- `controler` : corriger tout ce qui est « À CORRIGER » ; examiner « À REGARDER », où un nombre absent de la source peut être une invention.
- `echantillon` tire dix passages au hasard. Vérifier que chaque information se retrouve dans le lot rédigé, sans changement de sens, et que les paragraphes lus ne contiennent rien d'absent du lot source. De préférence par un sous-agent qui n'a pas rédigé. Une information perdue ou inventée : corriger, puis relire tout le lot concerné, car ce n'est probablement pas la seule.

Puis le PDF :

```
<py> <skill>/scripts/pdf.py <cours> [--proteger]
```

`--proteger` ouvre une fenêtre où l'utilisateur tape lui-même le mot de passe : le prévenir avant de lancer. Ne jamais demander, lire ni transmettre ce mot de passe dans la conversation. Dire que les `.md` et les images restent lisibles sans mot de passe, et qu'un mot de passe perdu ne se retrouve pas, mais que le PDF peut être refait.

Regarder les deux premières pages du PDF, puis, si l'utilisateur a choisi de ne pas garder les médias, `cours.py nettoyer <cours>`.

**Bilan** : les fichiers, le nombre de corrections, les passages à vérifier les plus importants (avec leur minute), les écarts avec la ressource, ce qui manque ou n'a pas pu être vérifié.

## Fichiers produits

```
<cours>/
  cours.pdf                page de garde, fiche technique, sommaire, résumé, cours, corrections
  cours-redige.md          texte rédigé, avec les images
  resume.md                liste à puces par partie
  corrections.md           corrections, passages à vérifier, écarts avec la ressource
  transcription-brute.md   sortie de la reconnaissance vocale, jamais modifiée
  images/                  012_00-35-10_titre-court.png
  travail/                 données des scripts : reprise, lots, informations de la page de garde
```

Ces documents contiennent le cours d'un tiers : ne pas les commiter, les publier ni les envoyer sans demande expresse de l'utilisateur et sans rappeler les conditions notées.
