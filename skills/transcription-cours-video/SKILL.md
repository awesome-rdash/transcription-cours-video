---
name: transcription-cours-video
description: Transcrit en local tout contenu parlé enregistré (cours, conférence, webinaire, formation ou recommandations en vidéo, par exemple les premiers secours en équipe) depuis un fichier, YouTube, Panopto, Moodle ou une autre plateforme, une vidéo ou toute une liste, et en tire un texte rédigé fidèle avec les images des diapos, un résumé, la liste des corrections et, sur demande, un PDF. À utiliser dès que l'utilisateur donne une vidéo ou un audio de ce genre, ou le lien d'une page de cours ou d'une playlist, et veut une transcription, des notes, un résumé, un polycopié ou « ce que dit l'intervenant », même sans prononcer le mot transcription ; aussi pour savoir quelles vidéos sont déjà faites, reprendre une transcription coupée, trancher les passages douteux ou les vérifier dans des sources fiables, faire ou refaire le PDF. Pas pour sous-titrer ou monter une vidéo.
---

# Transcription d'une vidéo parlée

Produire des documents qui remplacent l'écoute, pour un humain comme pour une IA. Deux qualités priment : **ne rien perdre** de ce que l'intervenant dit et **ne rien ajouter**. Quelqu'un apprendra ou agira d'après ce texte ; une dose devinée est pire qu'une dose marquée douteuse.

« Cours » désigne ici tout contenu parlé : cours, conférence, vidéo YouTube, formation, recommandations. L'utilisateur n'est pas forcément étudiant, ni l'intervenant enseignant : reprendre leurs mots.

Ce qui est mécanique est fait par les scripts de `scripts/`. Ne pas relire le cours entier à chaque étape : les scripts découpent, assemblent et contrôlent, Claude lit un lot à la fois. Le numéro d'un script est celui de son étape ; ceux sans numéro (`commun.py`, `images.py`, `redaction.py`, `mise_en_page.py`) sont partagés et ne se lancent pas.

## Démarrer

`<skill>` est le dossier de ce fichier. Lancer avec le Python du système (3.10 ou plus) :

```
python <skill>/scripts/0-installer-environnement.py verifier
```

- `"pret": true` : `<py>` est la valeur de `python`. Tous les autres scripts se lancent avec `<py>`.
- Sinon, dire ce qui sera installé (environnement Python dans `~/.transcription-cours-video/`, environ 500 Mo, puis au premier usage un modèle d'environ 1,6 Go, ou 3,1 Go pour le mode complet), **attendre l'accord**, puis `0-installer-environnement.py installer`.
- Carte NVIDIA présente sans `bibliotheques_nvidia` : proposer `installer --nvidia` (plus de 1 Go). Facultatif, le processeur suffit ; à l'essai, une MX450 de 2 Go allait 3,5 fois plus vite. Une fois installé, comparer avec `3-transcrire-audio.py tester --appareil cpu` puis `cuda`, et garder le plus rapide dans les réglages.

`~/.transcription-cours-video/reglages.json` garde ce qui est propre à l'utilisateur, pour ne pas le redemander. Tout est facultatif : `realise_par` (nom à mettre sur le PDF), `organisme`, `logo` (chemin d'une image), `diplome`, `annee_etude`, `annee_universitaire`, `semestre`, `dossier` (fichiers de travail, par défaut), `dossier_final` (fichiers finaux, par défaut), `appareil` (`cpu` ou `cuda`), `coeurs`, `lots`, `emplacements`. Y écrire seulement ce que l'utilisateur a donné et accepté de garder.

`emplacements` : règles de rangement par type de contenu, prioritaires sur `dossier` et `dossier_final`. Exemple :

```
"emplacements": [{"pour": "cours de la faculté", "dossier": "D:/Transcriptions/s<semestre>/<UE>",
                  "dossier_final": "G:/Mon Drive/Cours/Semestre <semestre>/<UE>", "pdf_seul": true}]
```

- Choisir la règle dont `pour` correspond au contenu ; aucune ou plusieurs : poser la question 5.
- `<semestre>` et `<UE>` viennent de la source ou de la personne, jamais devinés. `<UE>` est le dossier **déjà présent** qui porte ce numéro d'UE (2.5 et 2.05 sont la même, 2.1 et 2.11 non) ; son nom peut différer d'un emplacement à l'autre. Plusieurs : demander lequel. Aucun : pour le travail, le créer sur le modèle de ses voisins (`UE 2.5 Processus infectieux`) et l'annoncer avec les chemins ; pour les fichiers finaux, demander.
- `pdf_seul` : livrer avec `--pdf-seul`. Sans PDF demandé, ne rien livrer et le dire.

## 0. Préparer

### Regarder la source

Sans rien télécharger. Demander d'abord la source si elle manque : fichier, page de cours, vidéo ou playlist. Lire `references/plateformes.md` pour toute source en ligne. Puis obtenir la liste avec l'état de chaque vidéo :

```
<py> <skill>/scripts/1-recuperer-video.py lister <playlist YouTube | dossier> | <py> <skill>/scripts/0-suivre-cours.py lister
```

Pour une plateforme lue dans le navigateur, donner à `0-suivre-cours.py lister` un tableau JSON `[{"titre", "date", "duree" (secondes), "lien"}]` sur l'entrée standard. Recopier le tableau obtenu dans la réponse : ✅ fait, 🟠 commencé, 🔴 pas encore fait.

Relever au passage ce que la page et la première page de la ressource disent de l'intervenant, de l'organisme et du cours, et si des sous-titres existent : autant de questions en moins.

### Tout demander en un seul bloc

La personne répond une fois, puis laisse tourner : une question oubliée ici l'interrompra plus tard. Poser donc **toutes** les questions dans un même message numéroté, avant tout téléchargement, sans celles dont la réponse est déjà dite, lue dans la source ou dans les réglages. Proposer pour chacune une réponse par défaut, pour qu'on puisse répondre « ok » ou « 3 : non ». Droits et choix des vidéos n'ont pas de défaut.

1. **Vidéos**, s'il y en a plusieurs : lesquelles faire, même si l'utilisateur a donné le lien de tout le cours. Annoncer :
   - la durée totale ;
   - le temps de calcul : environ 27 min par heure de cours sur un processeur courant en mode rapide, nettement plus en mode complet ; l'étape 3 le mesure ;
   - la place : environ 50 Mo par heure d'audio, 150 Mo à 1 Go par heure de vidéo.
2. **Droits** : a-t-il l'accord de l'intervenant, de l'auteur ou de la plateforme (ou une licence qui le permet), et à quelles conditions ?
   - Noter la réponse telle quelle (`accord`, `partage`) et la respecter.
   - Si le support porte une mention (« ne peut être reproduit ni diffusé… »), la signaler et l'ajouter à `partage`.
   - Dire que l'audio est transcrit sur sa machine, mais que **le texte et les images des diapos sont lus par Claude, donc envoyés à Anthropic** : un accord « rien ne sort de chez toi » ne couvre pas cela.
3. **Support projeté** : a-t-il le fichier des diapos montrées dans la vidéo ? S'il en existe un sur la page du cours, le dire.
   - PDF de préférence, une diapo par page ; sinon PPTX, PPT ou ODP (il faut alors LibreOffice).
   - Ses pages remplacent les captures de la vidéo : images nettes, et termes techniques mieux reconnus.
   - **Autres documents** utiles, facultatifs : notes, polycopié, glossaire.
4. **Sous-titres existants**, s'il y en a : partir d'eux ou transcrire. Fournis par l'auteur, ils valent souvent mieux que Whisper ; automatiques, ils sont plutôt moins bons.
5. **Deux emplacements**, qui peuvent être le même. Si une règle d'`emplacements` s'applique, ne pas demander : annoncer les deux chemins complets, que la personne peut corriger pour cette fois. Sinon, les expliquer, et si elle range toujours ce type de contenu ainsi, proposer d'en garder la règle.
   - **Fichiers de travail** : le dossier complet du cours (`.md`, images, données de reprise, audio et vidéo). Conseiller un dossier local, hors Google Drive, OneDrive ou autre synchronisation : fichiers lourds et réécrits sans cesse. Il doit rester en place, sinon le cours n'est plus reconnu comme fait.
   - **Fichiers finaux** : une copie du texte rédigé, avec ses images, et du PDF s'il est voulu. C'est ce qu'on lit, range ou donne à une autre IA ; un dossier synchronisé convient. Le PDF peut y aller seul, si le texte rédigé doit rester avec les fichiers de travail.
6. **Audio et vidéo** : garder ou supprimer à la fin.
7. **PDF** : en veut-il un, en plus des fichiers `.md` ? Si oui, protégé par un mot de passe ou non. Dire qu'il demandera de trancher les passages douteux.
8. **Page de garde, seulement si PDF** : dans la même question, lister ce qui a été trouvé et ce qui manque.
   - Toujours : intervenant, auteurs du support, organisme, nom de la personne qui réalise le document.
   - Pour un cours, aussi : diplôme, année, semestre, UE, type et numéro de séance. Ne citer que ce qui a un sens pour ce contenu : pas de semestre pour une conférence.
   - Une information inconnue reste vide, sa ligne disparaît ; ne jamais la deviner.
9. **Adresse du flux**, seulement pour une plateforme avec compte : elle peut s'ouvrir sans connexion.
   - Panopto : elle passe toujours par le presse-papiers, sans que Claude la voie. Prévenir que son contenu sera remplacé.
   - Autre plateforme : prévenir si elle doit passer par la conversation ; si l'utilisateur ne le veut pas, suivre « Presse-papiers » dans `references/plateformes.md`.
10. **Mode**, « rapide » par défaut. Les deux gardent la relecture complète et les doutes à trancher :
    - **rapide** : modèle `large-v3-turbo` ; les doutes sont vérifiés seulement avec la diapo, le support et les documents fournis ;
    - **complet** : modèle `large-v3`, plus lourd et plus lent ; les doutes et les écarts sont aussi cherchés dans des sources externes fiables (collèges d'enseignants de médecine, HAS…). Dire que les termes cherchés partent sur internet, jamais le nom de l'intervenant ni le texte du cours.

**Ne rien télécharger avant la réponse.** Ensuite, ne redemander que ce qu'on ne pouvait pas savoir avant : le feu vert après l'extrait de l'étape 3, et les passages douteux à la fin.

## 1. Récupérer

Un dossier par cours. Les informations connues vont sur l'entrée standard :

```
<py> <skill>/scripts/0-suivre-cours.py creer <dossier de travail> <<'FIN'
{"titre": "", "lien": "", "date_video": "AAAA-MM-JJ", "intervenant": "", "auteurs_support": [], "organisme": "",
 "diplome": "", "annee_etude": "", "annee_universitaire": "", "semestre": "", "ue_numero": "", "ue_nom": "",
 "type": "CM, conférence, formation...", "numero": "", "ressource": "nom et version", "accord": "", "partage": "", "realise_par": "", "mode": "rapide", "pdf": false}
FIN
```

`mode` : `"rapide"` ou `"complet"`. `pdf` : `false`, `true` ou `"protégé"`. Omettre les champs vides. `fichier` remplace `lien` pour un fichier local. `0-suivre-cours.py completer <cours>` ajoute ou corrige ensuite.

Si l'utilisateur a choisi de partir de sous-titres existants : `1-recuperer-video.py sous-titres <cours> <fichier|url>`. L'étape 3 est alors inutile.

```
<py> <skill>/scripts/1-recuperer-video.py audio <cours> <source>
<py> <skill>/scripts/1-recuperer-video.py video <cours> <source>      # inutile pour un fichier local
<py> <skill>/scripts/1-lire-documents.py <cours> <support et autres documents>  # texte page par page dans travail/ressource.md
```

Ne jamais écrire l'adresse directe d'un flux dans un fichier ni dans un argument de commande : la passer sur l'entrée standard avec `-` comme source. Seul le lien de la page est gardé.

Panopto se récupère en une fois avec `1-recuperer-video.py page`, voir `references/plateformes.md`.

## 2. Extraire les diapos

Une image par diapo :

- horodatages fournis par la plateforme : `2-extraire-diapos.py horodatages <cours> [vidéo]`, liste `[{"t", "titre", "texte"}]` sur l'entrée standard ;
- sinon : `2-extraire-diapos.py detecter <cours> <vidéo>`. Trop ou trop peu de diapos : relancer avec un autre `--seuil` (plus bas, plus de diapos).

**Support projeté fourni** : remplacer les captures par ses pages.

```
<py> <skill>/scripts/2-analyser-support.py remplacer <cours> <support>
```

Une page identique à la capture est prise d'office. Si elle diffère par endroits, elle est seulement proposée. Regarder toutes les planches `travail/support-NN.png` (à gauche la capture, à droite la page), les pages à choisir d'abord :

- différence sans portée (caméra dans un coin, pointeur, animation pas finie) : `2-analyser-support.py page <cours> 3 7` ;
- annotation de l'intervenant, chiffre ou texte modifié depuis : garder la capture, c'est elle qui a été montrée ;
- mauvaise page prise d'office : `2-analyser-support.py capture <cours> 5`.

Aucune correspondance : les captures restent, le dire dans le bilan. Un support reçu plus tard se traite de même, sans refaire la rédaction ; relancer ensuite `5-controler-et-assembler.py assembler`, et le PDF s'il existe.

Lire ensuite les planches `travail/planche-NN.png` (neuf diapos par image) et donner les titres manquants : `2-extraire-diapos.py titrer <cours>` avec `{"3": "Titre court", "7": null}`. `null` retire ce qui n'est pas une diapo (caméra, bureau, doublon). Titres courts, repris de la diapo. À finir avant l'étape 4, car les numéros sont ensuite figés.

Sans diapos : pour une démonstration filmée, garder les images qui montrent un geste, un schéma ou un matériel. Si l'image n'apporte rien (intervenant face caméra), sauter cette étape ; le texte est alors découpé toutes les dix minutes.

## 3. Transcrire

Toujours en local. Un service en ligne seulement si l'utilisateur le demande expressément.

Choisir dans la ressource et les titres des diapos 20 à 60 termes techniques et noms propres (pas de mots courants, la place est limitée) :

```
<py> <skill>/scripts/3-transcrire-audio.py tester <cours> --langue fr --mots "terme, nom propre, ..."
```

Le mode du cours choisit le modèle. Une carte graphique de 2 Go peut manquer de mémoire pour `large-v3` : le script continue alors sur le processeur, plus lent. Montrer l'extrait, la durée estimée et l'appareil, puis demander le feu vert. Si `large-v3` est trop long, proposer de passer en rapide (`0-suivre-cours.py completer`) avant `lancer` : ensuite, le modèle ne change plus. Lancer en tâche de fond, avec les mêmes options :

```
<py> <skill>/scripts/3-transcrire-audio.py lancer <cours> --langue fr --mots "..."
```

Après une coupure, relancer la même commande : elle repart du dernier passage écrit. Ne pas modifier `travail/segments.jsonl`.

## 4. Corriger et rédiger, un lot à la fois

```
<py> <skill>/scripts/4-decouper-en-lots.py <cours>
```

écrit `transcription-brute.md` et des lots `travail/lots/NN.md` (diapos, texte de la diapo s'il est connu, passages horodatés). Lire `references/redaction.md`, puis pour chaque lot écrire `NN.redige.md`, `NN.resume.md` et `NN.corrections.jsonl`.

Pour garder le même plan partout, décider d'abord des grandes parties (`##`) à partir des titres de `travail/diapos.json`. Au-delà de trois lots, et si des sous-agents sont disponibles, en confier un par lot, trois à la fois au plus. Donner à chacun : le chemin du lot, `references/redaction.md`, la liste des grandes parties avec leurs diapos, les termes du cours, `travail/ressource.md`. Son texte revient dans les fichiers, pas dans la conversation.

## 5. Contrôler et relire

```
<py> <skill>/scripts/0-suivre-cours.py completer <cours>      # {"redaction_modele": "...", "redaction_effort": "...", "manques": ["12:00-13:30 inaudible"]}
<py> <skill>/scripts/5-controler-et-assembler.py controler <cours>
<py> <skill>/scripts/5-controler-et-assembler.py assembler <cours>
```

- `redaction_modele` : le modèle qui a rédigé. `redaction_effort` : seulement si l'utilisateur ou la session l'indique. `relecture_modele` : le modèle qui a fait la relecture complète, une fois faite.
- `controler` : corriger tout ce qui est « À CORRIGER » ; examiner « À REGARDER », où un nombre absent de la source peut être une invention.

**Relecture complète par Opus, toujours**, avant l'étape 6. Un sous-agent Opus (`model: "opus"`) qui n'a pas rédigé, un pour trois lots au plus. Lui donner les chemins de `NN.md`, `NN.redige.md`, `NN.resume.md`, `NN.corrections.jsonl`, des images et de `references/redaction.md`. Il compare tout le lot, dans les deux sens, et cherche surtout :

- une phrase de l'oral, même fidèle, que la diapo **contredit ou précise** sur une conduite, sans que ce soit noté : sens d'un délai (avant ou après), effet inverse, condition ;
- une négation, un « sauf », un chiffre ou un nom perdu, ajouté ou changé ;
- dans le résumé, un mot qui restreint ou élargit ce qui a été dit, une complication ou une condition oubliée.

Il rend une liste (moment, texte, source, diapo, gravité) sans rien modifier. Vérifier chaque point sur le lot et l'image, corriger ce qui est une faute de rédaction, noter les écarts et les doutes dans `NN.corrections.jsonl`, puis relancer `controler`. Sans Opus disponible : le dire dans le bilan, et vérifier au moins les dix passages au hasard de `5-controler-et-assembler.py echantillon <cours>`.

## 6. Faire trancher les doutes

- **Sans PDF** : montrer la liste et proposer de trancher, sans l'exiger. Les points laissés ouverts gardent leur marque `⚠` dans le texte.
- **Avec PDF** : c'est la version finale, elle ne se fait **qu'une fois chaque doute et chaque écart tranché par la personne qui la génère**, ou noté « doute maintenu » (point 4). Le script la refuse sinon.

1. **Lister** les points numérotés :

   ```
   <py> <skill>/scripts/6-trancher-doutes.py lister <cours>
   ```

   Ne garder que ce qui change un fait ou une conduite : une nuance de mots suit la diapo sans question (`references/redaction.md`).
2. **Vérifier dans des sources externes**, seulement en mode complet, ou si la personne le demande ici. Suivre `references/sources.md`, puis relancer `lister`, qui affiche alors les sources.
3. **Demander**, tous les points en une fois, avec pour chacun la minute, le lien de la page, ce qui a été entendu, ce que dit la diapo ou la ressource, la source trouvée s'il y en a une, et les choix possibles. Proposer une lecture si elle est probable, en disant sur quoi elle repose, mais **ne jamais décider à la place de la personne**, même si la réponse paraît évidente.
4. **Attendre** : la personne réécoute, cherche ou répond. « Impossible à savoir » est une réponse : le passage est alors retiré, ou gardé avec la mention *(inaudible)*, comme elle le souhaite.

   Un doute qui subsiste et peut compter pour la pratique ne bloque pas le PDF, mais **s'y voit** : le noter `doute maintenu : <pourquoi>` et en faire un encadré `**Doute** :` (`references/redaction.md`). Claude peut le noter lui-même après avoir présenté le point : signaler un doute n'est pas le trancher.
5. **Noter** ses réponses, toutes ensemble car les numéros changent après chaque appel :

```
<py> <skill>/scripts/6-trancher-doutes.py noter <cours> <<'FIN'
{"1": "confirmé à l'écoute : 5 mg", "2": "garder l'oral et citer la diapo"}
FIN
```

6. **Mettre en accord** `NN.redige.md` et `NN.resume.md` avec chaque décision, et retirer les marques `[⚠ à vérifier, ...]` correspondantes.
7. **Relancer** `controler` et `assembler`. Inutile si un PDF suit : il le fait.

## 7. Faire le PDF, s'il est voulu

L'utilisateur peut aussi le demander plus tard : poser alors la question 8 de l'étape 0, puis faire l'étape 6.

```
<py> <skill>/scripts/7-creer-pdf.py <cours>
```

Regarder les deux premières pages du PDF, une page avec un encadré, et la notice en dernière page. Elle dit comment le document a été fait et se remplit seule.

**Mot de passe**, avec `"pdf": "protégé"` (ou `--proteger`) :

- le script ouvre une fenêtre où l'utilisateur tape lui-même le mot de passe : le prévenir avant de lancer ;
- ne jamais demander, lire ni transmettre ce mot de passe dans la conversation ;
- dire que les `.md` et les images restent lisibles sans mot de passe, et qu'un mot de passe perdu ne se retrouve pas, mais que le PDF peut être refait.

**Cours rédigé avant la mise en valeur** (ni gras ni encadrés) : si la personne refait son PDF, proposer de l'ajouter dans les `NN.redige.md` et `NN.resume.md` d'après « Mettre en valeur » de `references/redaction.md`, sans changer un mot, puis relancer `7-creer-pdf.py`.

## 8. Livrer et faire le bilan

Copier les fichiers finaux, avec ou sans PDF, sauf si les deux emplacements sont le même :

```
<py> <skill>/scripts/8-livrer-fichiers.py livrer <cours> <dossier final>      # --pdf-seul : seulement le PDF
```

- Le relancer après toute modification du texte ou du PDF.
- Le PDF livré porte un nom lisible, tiré des informations du cours : `S3 - UE 2.11 - CM 4 - Médicaments du tube digestif.pdf`. Ce qui est inconnu disparaît (`Titre.pdf` pour une conférence). S'il change, l'ancienne copie livrée au même endroit est remplacée.
- Emplacements identiques et PDF fait : `livrer <cours> <cours> --pdf-seul` pose la copie bien nommée à côté de `document.pdf`.
- PDF protégé : rappeler que le texte rédigé copié à côté se lit sans mot de passe, et proposer `--pdf-seul`.

Puis, si l'utilisateur a choisi de ne pas garder les médias : `8-livrer-fichiers.py nettoyer <cours>`.

**Bilan** : les deux emplacements, les fichiers, le nombre de corrections, les décisions prises, les doutes maintenus, les points vérifiés dans une source et ceux où rien n'a été trouvé, ce qui manque ou n'a pas pu être vérifié.

## Fichiers produits

Dans le dossier de travail ; `livrer` copie `texte-redige.md`, `images/` et le PDF, sous son nom lisible, dans `<dossier final>/<cours>/`.

```
<cours>/
  document.pdf             seulement si demandé : page de garde, fiche technique, sommaire, résumé, texte, corrections et décisions, notice
  texte-redige.md          texte rédigé, avec les images
  resume.md                liste à puces par partie
  corrections.md           corrections, incertitudes, écarts avec la ressource, décisions
  transcription-brute.md   sortie de la reconnaissance vocale, jamais modifiée
  images/                  012_00-35-10_titre-court.png
  travail/                 données des scripts : reprise, lots, informations de la page de garde
```

Ces documents contiennent le travail d'un tiers : ne pas les commiter, les publier ni les envoyer sans demande expresse de l'utilisateur et sans rappeler les conditions notées.
