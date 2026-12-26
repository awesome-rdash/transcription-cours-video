# Plan : ranger le skill en trois phases, et séparer le moteur des règles (25 décembre 2026)

État : **lots 0 à J faits** sur la branche `refactor-trois-phases`, version 0.12.0. Pas encore fusionnée dans `main`.
Reste, avec l'accord de la personne :
- « un cours seul par workflow » (section 3.5, point 1, et lot G), qui attend sa mesure ;
- la migration des vrais cours et ce qui la suit (section 8, étapes 3 à 8 ; section 9, « Hors du dépôt »).

Ce plan est maintenant une archive : ce qui vaut est dans `conception/architecture.md`, `conception/recettes/`, `conception/decisions/` et les formats du skill. En cas de désaccord, ce sont eux qui l'emportent. Restent utiles ici : la correspondance des anciens noms (3.3), la migration (8), les prompts des autres sessions (10). Les sections 11 et 12 disent l'état d'avant les lots.

Relevé au départ sur la branche `refactor-trois-phases` (`5e3b005`, version 0.11.0). Les numéros de ligne sont à relever de nouveau avant chaque lot.
Les chemins sans préfixe partent de `skills/transcription-cours-video/`.

## 1. Contexte, but, décisions prises

**Pourquoi.** Le skill compte environ 190 fichiers. Les étapes se lisent les unes les autres, et les règles d'écriture sont mêlées au code qui lance les outils. Ajouter un export ou une source oblige à toucher plusieurs étapes.

**But.**
- Ajouter un export ne touche que la phase 3. Ajouter une source ne touche que la phase 1.
- Changer une règle de rédaction ou de relecture ne touche aucun script du moteur. Changer le moteur ne change aucun texte produit.

**Les phases.**

| Phase | Ce qu'elle fait | Ce qu'elle rend |
|---|---|---|
| 0. Préparer | installer, poser les questions, tenir le registre des cours | la fiche du cours |
| 1. Récupérer | audio, vidéo, documents, support, diapos | le dossier des sources (contrat 1→2) |
| 2a. Transcrire | Whisper, répartition des vidéos en cours, rédaction | les lots rédigés |
| 2b. Relire | contrôles, relecture complète par Opus, autres passes selon le niveau, résumé | le pivot (contrat 2→3) |
| 2c. Écouter | écoute humaine, points tranchés, reprise | le pivot, refait |
| 3. Exporter | PDF, dossier d'export, plus tard Word, EPUB | les fichiers finaux |

**Déjà décidé par la personne** (ce plan ne le rouvre pas).
- Contrat 2→3 : un document pivot JSON, versionné. Tout export ne lit que lui et les fichiers qu'il désigne.
- Un seul dossier d'export autonome par cours. Le site `ifsi-psl-cours` et le générateur de cartes le lisent sans jamais exécuter ni importer un fichier Python du skill.
- **Tout ce qui est entré ressort.** Le dossier d'export contient toutes les entrées du cours : support d'origine, documents donnés, audio, vidéo si elle est gardée, sous-titres d'origine, transcription brute, texte extrait. Chaque outil y prend ce qu'il veut. Restent dehors : `accord`, les chemins de la machine, et les sources externes (un collège par exemple), qui sont citées, jamais copiées (section 4.6).
- **Noms dans le dossier d'export** : `<périmètre> - <arborescence dans le périmètre> - <type d'export>.<ext>`, par exemple `IFSI - S3 - UE 2.11 Pharmacologie et thérapeutiques - CM 4 Médicaments du tube digestif - PDF transcrit.pdf`. Une table fermée donne les types. Une seule fonction fabrique tous les noms (section 4.6).
- **Quatre Markdown dans le dossier d'export**, chacun un seul sujet : « Cours complet rédigé » (la version finale seule, avec ses encadrés, sans tableau), « Résumé du cours », « Corrections et doutes », « Transcription brute non corrigée ». Le PDF réunit les trois premiers, et se fabrique depuis le pivot, jamais depuis ces fichiers (section 4.6).
- **Ce que disent les sources s'affiche à la diapo concernée**, dans le PDF, sur le site et dans le texte que lit le générateur de cartes. Les sources servent à corriger, pas à compléter : leur apport est dans l'encadré Écart, avant comme après la décision. Il n'y a ni fichier ni partie « Compléments ». Un champ `apport` est ajouté à chaque source d'un point (section 4.6).
- **Un seul encadré visible : « Écart »**, rose, avant et après la décision. Pour un lecteur, un doute et un écart sont la même chose. Sa dernière ligne dit l'état : « Pas de décision humaine prise. », ce qui est retenu et par qui, ou « Doute maintenu : » et la raison. L'encadré « Doute » disparaît. Les deux types restent dans les données (section 4.5).
- **Niveau 4, plus tard, pas construit** : lire tout le cours et chercher dans les sources de quoi le compléter. Aucun champ vide ni code aujourd'hui. `niveau` refuse 4. Ce qu'il toucherait est en section 7.
- **Dossier des exports à part, dossiers les plus courts possible, noms de fichiers complets.** Essai fait : un nom de fichier peut dépasser 259 caractères de chemin ; c'est la longueur du dossier qui compte. Règle : dossier + 13 ≤ 259, nom ≤ 255, aucune coupe de titre dans un nom de fichier. La racine se propose courte, sur le disque des cours. Dans une livraison ailleurs, la limite de 259 et la coupe restent (section 4.6).
- **Les cours dont le champ « Partage » porte une phrase de confidentialité** (4 cours) ont les mêmes droits que les autres : PDF fait et publié comme les autres, fiche non récrite. Leur champ s'imprime tel quel.
- **Tous les cours passent au nouveau rangement**, les 141 existants comme les nouveaux, par une seule migration (section 8). Le code ne lit plus l'ancien rangement. Les noms de scripts, d'étapes et de dossiers sont libres. L'audio n'est jamais supprimé.
- Le moteur permet plusieurs profils de règles. Un seul est livré : « cours IFSI / faculté », qui reprend les règles actuelles.
- Phase 2b : trois niveaux choisis au lancement, **3 par défaut** (section 6). 1, rapide : contrôles, relecture complète par Opus, seconde écoute par Whisper des passages douteux, aucune écoute humaine prévue, tous les points non traités sont montrés. 2, courant : plus l'écoute du cours par la personne. 3, complet : plus la vérification dans des sources externes, nommées à la personne au moment du choix. La relecture complète par Opus reste due à tous les niveaux. Une écoute humaine reste possible plus tard sur un cours de niveau 1.
- Diapos en phase 1, répartition en phase 2a.
- Un export peut se faire après 2b, en version provisoire, même si une écoute humaine est prévue. **Le PDF provisoire est permis.** Il montre chaque doute et chaque écart pas encore tranché dans un encadré Écart qui finit par « Pas de décision humaine prise. » (section 4.5). Le mot « provisoire » est dans le nom du fichier.
- **Le site ne refait jamais le PDF.** Il publie celui du skill tel quel, provisoire compris (section 4.6).
- Les Markdown sont des exports : ils quittent la racine du cours. La reprise après écoute ne lance plus le PDF ni la livraison. Une seconde écoute reportée s'écrit dans la fiche (`reecoute_a_faire`).
- Les noms de fichiers portent le numéro de la phase et disent ce que fait le fichier. Aucun fichier fourre-tout.
- Sources et exports futurs : prévoir l'emplacement, ne rien ajouter maintenant.
- Les textes produits ne changent pas, hors niveaux de 2b, version provisoire, champ `apport` des sources, encadré Doute réuni à l'encadré Écart, et lignes des sources dans la fiche du PDF.
- **Workflows.** Un cours seul passe par les mêmes workflows que plusieurs. Un nouveau workflow titre les diapos. Les consignes « sans l'outil Workflow » sont réunies dans un seul fichier. Détail en section 3.5.
- **Workflows écartés** : la recherche de sources par plusieurs agents en parallèle, Whisper, les questions, l'écoute humaine (section 3.5).

**Méthode.** Celle du plan R-284 du générateur de cartes : constat des mélanges, rangement visé, table « qui peut importer quoi » gardée par un test, lots successifs avec une preuve chacun, sortie témoin comparée avant et après, une seule fusion à la fin.

**État de départ mesuré.** `python -m unittest discover -s tests` : 121 tests, tous réussis, en 56 s. `ruff` n'a pas été lancé.

## 2. Constat

### 2.1 Ce qui est bon et ne doit pas bouger

- Les trois règles de `CLAUDE.md` (un fichier un sujet, un seul domicile, dépendances dans un seul sens) et leurs tests (`tests/test_depot.py:46-177`). Le plan les prolonge, il ne les remplace pas.
- `socle/` : bibliothèque standard seulement, gardé par `test_depot.py:112-114`.
- Les scripts d'entrée courts (80 lignes au plus) qui ne font qu'appeler un domaine.
- Les workflows : ils ne lisent aucun fichier, fixent modèle et effort, et renvoient aux consignes par un chemin (`workflows/texte.js:29-47`).
- Le format `NN.corrections.jsonl` et le cycle doute, écart, décision (`cours/corrections.py`).
- La page d'écoute, qui corrige le texte dans ses fichiers de lots et détecte les conflits (`ecoute/report.py:39-72`).
- Le registre des cours et l'identifiant stable d'un cours (`cours/registre.py:17`).
- `cours/fiche_technique.py` : il choisit déjà, champ par champ, ce qui sort du dossier pour un autre programme. C'est le début du pivot.
- Aucun module de `cours/` n'importe un domaine (vérifié par `grep`).

### 2.2 Mélanges entre phases, dans le code

| Où | Quoi | Phases mêlées |
|---|---|---|
| `scripts/repartition/composition.py:13` | importe `ecoute.serveur.audio_du_cours` pour trouver l'audio | 2a lit 2c |
| `scripts/repartition/composition.py:11-12` | importe `diapos.extraction.nom_image` et `diapos.planches.planches` | 2a lit 1 |
| `scripts/repartition/composition.py:20` | importe `transcription.relecture.en_secondes`, simple conversion de temps | rangement |
| `scripts/repartition/recalage.py:4` | importe `recuperation.recadrage.recadrer` | 2a lit 1 |
| `scripts/recuperation/sous_titres.py:10,86` | écrit `segments.jsonl`, `transcription.json` et la fiche technique | 1 écrit les produits de 2a |
| `scripts/recuperation/flux.py:107-109` | écrit `duree` dans `travail/infos.json` | 1 écrit dans le fichier de tous |
| `scripts/2-extraire-diapos.py:35` | regarde `travail/lots/*.redige.md` pour refuser | 1 lit 2a |
| `scripts/transcription/relecture.py:3-4,27` | la seconde écoute lit les points ouverts des corrections | une passe de 2b rangée en 2a |
| `scripts/ecoute/rendu.py:3` | importe `pdf.contenu.rendre` | 2c lit 3 |
| `scripts/ecoute/donnees.py:6`, `etat.py:11`, `report.py:13`, `rendu.py:4` | importent `redaction.marques` | 2c lit 2a |
| `scripts/ecoute/report.py:12` | importe `redaction.decisions.lever` | 2c lit 2b |
| `scripts/pdf/document.py:14-15,61-63` | lance `controler` puis `assembler` avant de mettre en page | 3 exécute 2b |
| `scripts/pdf/document.py:28`, `pdf/contenu.py:13-15` | lit `texte-redige.md`, `resume.md`, `corrections.md` et en retire l'en-tête | 3 relit un produit pour humains |
| `scripts/pdf/bilans.py:14-25`, `pdf/notice.py:19` | lit `cours.lots`, `cours.diapos`, `cours.transcription`, `cours.corrections()` | 3 lit `travail/` |
| `scripts/7-creer-pdf.py:29` | lit `travail/infos.json` pour savoir si le PDF est protégé | 3 lit `travail/` |
| `scripts/livraison/copie.py:39-42` | lit `travail/ecoute.json` et `travail/infos.json`, y écrit `livres` | 3 lit et écrit `travail/` |
| `scripts/cours/registre.py:14,54` | un cours est « fait » si quatre fichiers Markdown et le PDF existent | 0 dépend des produits de 3 |
| `scripts/cours/fiche_technique.py` | appelé par `recuperation/sous_titres.py:86`, `transcription/lancement.py:94`, `redaction/assemblage.py` | un produit écrit par trois phases |

`conception/architecture.md:79` permet ces liens : un domaine peut importer « un autre domaine dont il reprend le travail ». Le test ne refuse que les cycles (`test_depot.py:117-128`). La règle est à remplacer, pas seulement à appliquer.

`travail/infos.json` mêle cinq choses : l'identité du cours et ses droits, les réglages de la phase 2 (`modele`, `sources_externes`, `ecoute_humaine`), ceux de la phase 3 (`pdf`), l'état d'avancement (`contenu_verifie`, `relecture_modele`, `relecture_humaine`) et des chemins de la machine (`livres`, `logo`). `cours/creation.py:36-37` y pose des valeurs par défaut de la phase 2.

### 2.3 Mélanges entre moteur et règles

| Où | Règle écrite dans le moteur |
|---|---|
| `scripts/pdf/reperes.py:6-40` | les encadrés, leur mot, leur sens (`REPERES`, `ENCADRES`, `REPERE_ORAL`, `A_SAVOIR`) |
| `scripts/redaction/assemblage.py:11-21` | les quatre légendes du texte (`LEGENDE_*`) |
| `scripts/redaction/controles/oral.py:10,19` | les encadrés « dits par nature », et le seuil 0,6 |
| `scripts/redaction/controles/longueurs.py:11` | 60 mots par paragraphe |
| `scripts/redaction/controles/ensemble.py:34` | texte « très court » sous un quart de l'oral |
| `scripts/redaction/lots.py:13-14` | 15 diapos par lot au plus |
| `scripts/pdf/contenu.py:48-51` | la forme de l'encadré Écart et de « Réponse » |
| `assets/ecoute/ecoute.html:61`, `bloc.js:32`, `point.js:9-14` | la légende 🗣 et les réponses proposées pour un doute |
| `assets/pdf/document.css:140-141`, `assets/ecoute/ecoute.css:162-163` | une classe par encadré |
| `workflows/texte.js:31,42`, `workflows/resume.js:38,40` | le chemin en dur des consignes de rédaction, de relecture et de résumé |

Dans les consignes, le mélange est inverse : des fichiers de règles portent de la mécanique.
- `references/formats/corrections-jsonl.md` : le format du fichier, et aussi quand écrire un doute ou un écart.
- `etapes/5-relire.md` et `etapes/6-trancher.md` (77 et 76 lignes) : ordre des commandes, et règles de relecture données aux sous-agents.
- `references/plusieurs-cours/*.md` : rôles du moteur, qui renvoient aux étapes pour les règles.
- `references/questions.md` : douze questions, qui servent aux phases 1 (vidéos, droits, support, sous-titres), 2 (modèle, sources externes, écoute) et 3 (emplacement, PDF).

### 2.4 Mort, en double, à supprimer

- `fiche-technique.json` : le pivot le contient en entier. Il disparaît.
- `texte-redige.md`, `resume.md`, `corrections.md` à la racine du cours : ils deviennent un export. Le PDF ne les relit plus.
- `scripts/livraison/` : la livraison devient l'export « dossier » avec une destination. Ses deux modules passent dans `phase3/dossier/`, le paquet disparaît.
- `scripts/cours/verrous.py` : deux de ses trois refus deviennent un état écrit dans le pivot (section 4.5).
- `ecoute/serveur.py:166-169` (`audio_du_cours`) et `transcription/audio.py:13` : deux façons de trouver l'audio. Une seule reste, dans `sources_du_cours/`.
- `pdf/contenu.py:13-15` (`corps`) : retire un en-tête que `redaction/entete.py` vient d'écrire. Disparaît avec la lecture du pivot.
- La règle « un autre domaine dont il reprend le travail » de `conception/architecture.md:79`.
- Les noms de scripts cités dans des messages d'erreur du moteur (`ecoute/serveur.py:169`, `pdf/document.py:59`, `redaction/lots.py:46`, `repartition/composition.py:43`, `transcription/audio.py:13`, `cours/verrous.py:14,21-22`) : chaque renommage les casse. Le message dit quoi faire, l'étape dit avec quel script.

### 2.5 Critique du découpage demandé

Trois points posent un vrai problème. Le plan les traite sans rouvrir les décisions.

1. **2a, 2b et 2c ne sont pas trois phases indépendantes.** `workflows/texte.js:53-69` rédige un groupe de lots puis le fait relire par Opus dans le même passage. La page d'écoute modifie directement `NN.redige.md` (`ecoute/blocs.py:10`, `ecoute/report.py:61-72`). Les trois travaillent sur les mêmes fichiers. Le plan garde donc **une phase 2, avec un seul dossier de travail**, et 2a, 2b, 2c comme un ordre : une sous-phase peut importer une sous-phase d'avant, jamais l'inverse. Les contrats de données sont 1→2 et 2→3.
2. **La répartition (2a) fabrique un produit de la phase 1.** Elle a besoin de la transcription pour décider, mais elle crée un nouveau dossier de cours avec son audio et ses diapos (`repartition/composition.py:126`). Elle n'importera pas la phase 1 : ce qu'elle partage avec elle (où est l'audio, le nom d'une image, le recadrage des temps, les planches) passe dans `sources_du_cours/`, le domicile du contrat 1→2.
3. **Les diapos (phase 1) demandent une IA** pour les titres et pour choisir entre la vidéo et le support. La phase 1 n'est donc pas « sans agent ». Cela ne gêne pas la frontière : elle ne lit rien de la phase 2.

### 2.6 Les workflows couvrent les séries, pas le reste

Vérifié dans le code. Un seul point de la liste reçue est à nuancer, le dernier.

| Où | Constat |
|---|---|
| `etapes/4-rediger.md:3,15-33`, `etapes/5-relire.md:19,54-60` | un cours seul passe par `texte.js` et `resume.js`, mais l'agent principal fait lui-même le reste de 5a, 5b et la fin de 5c |
| `workflows/plusieurs-cours.js:13` | le workflow des séries accepte une liste d'un seul cours : il ne refuse qu'une liste vide. `references/plusieurs-cours.md:10` conseille déjà un premier lancement sur un seul cours |
| `etapes/6-trancher.md:46,56` | en 6b et 6c, l'agent principal lance ses sous-agents Opus à la main. `workflows/reprise.js:13` accepte pourtant un seul cours |
| `etapes/2-extraire-diapos.md:14,22` | l'étape 2 n'a aucun workflow : l'agent principal ouvre lui-même `travail/support-NN.png` pour choisir entre capture et page, et `travail/planche-NN.png` pour titrer |
| `etapes/4-rediger.md:35-47`, `etapes/5-relire.md:22-28,62-71`, `references/repartir-les-cours.md:20`, `references/plusieurs-cours.md:3`, `references/ecouter-sans-claude.md:33` | la voie « sans l'outil Workflow » est écrite à cinq endroits |
| `references/plusieurs-cours/enqueter.md:3`, `finir.md:3`, `controler.md:3` | les consignes des agents renvoient aux étapes (`etapes/5-relire.md`, `etapes/6-trancher.md`) pour leur procédure. `integrer.md` n'y renvoie pas. `regles.md:9` doit donc dire à l'agent de ne faire qu'une partie du fichier d'étape |
| `conception/decisions/2026-12-24-workflows.md`, « Ce qui reste ouvert » | le gain en tokens et en durée n'a jamais été chiffré. Un sous-agent n'a pas l'outil Workflow |

Nuance : `etapes/6-trancher.md` ne répète pas une voie « sans workflow ». Il n'a que la voie à la main ; le workflow n'est cité que dans `references/ecouter-sans-claude.md`.

## 3. Rangement visé

### 3.1 Convention de nommage

**Règle générale.** Un nom se comprend seul, hors de son dossier. Il dit ce que fait le fichier (« verbe + objet ») ou ce qu'il décrit (un nom précis, avec son complément). Il a au moins deux mots. Deux fichiers de code ne portent jamais le même nom, même dans deux dossiers.

| Sorte de fichier | Forme du nom | Où se voit le numéro de phase |
|---|---|---|
| Script d'entrée | `scripts/<phase>-<verbe>-<objet>.py` | dans le nom : `2b-assembler-pivot.py` |
| Module Python d'une phase | `scripts/phase<N>/[<sujet>/]<verbe>_<objet>.py` | dans le dossier : `phase2b/controles/controler_nombres.py` |
| Module Python partagé | `scripts/<paquet partagé>/<nom précis>.py` | pas de numéro : il sert à plusieurs phases |
| Étape (procédure du moteur) | `etapes/<phase>-<verbe>-<objet>.md` | dans le nom |
| Workflow | `workflows/<phase>-<verbe>-<objet>.js` | dans le nom |
| Ressources d'une phase | `assets/<phase>-<sujet>/<verbe>-<objet>.<ext>` | dans le dossier |
| Consigne de règles | `regles/<profil>/<phase>-<verbe>-<objet>.md` | dans le nom |
| Consigne d'un agent de workflow | `references/agents-des-workflows/<phase>-<verbe>-<objet>.md` | dans le nom |
| Autre référence du moteur | `references/[<sujet>/]<nom précis>.md` | pas de numéro : elle sert à plusieurs phases |

- Les phases s'écrivent `0`, `1`, `2a`, `2b`, `2c`, `3`. Un workflow qui couvre toute la phase 2 porte `2`.
- **Contrainte de Python.** Un module dont le nom commence par un chiffre ou contient un tiret ne s'importe pas avec `import`. Le numéro est donc porté par le dossier, sous une forme importable : `phase0`, `phase1`, `phase2a`, `phase2b`, `phase2c`, `phase3`. On écrit `from phase2b.controles.controler_nombres import controler_nombres`. Les scripts d'entrée gardent chiffre et tiret : ils sont lancés, jamais importés (le test les charge par `import_module`, `test_depot.py:142-144`).
- **Ce qui sert à plusieurs phases** n'a pas de numéro et porte le nom de son sujet. Six paquets, nommés dans le test (section 3.2). En ajouter un demande de modifier le test, donc une décision.
- Les noms des fonctions ne changent pas, sauf quand un fichier est coupé.
- Les noms interdits restent : `commun`, `utils`, `outils`, `divers`, `helpers` (`test_depot.py:50`).
- Un nom qui demande un « et » annonce deux fichiers. `5-controler-et-assembler.py` est coupé en deux scripts. `6-ecouter-et-corriger.py` est renommé.

**Test de la convention**, dans `tests/test_depot.py`, classe `Architecture` :
1. chaque script à la racine de `scripts/` correspond à `^(0|1|2a|2b|2c|3)-[a-z]+(-[a-z]+)+\.py$` (remplace `test_scripts_a_la_racine_tous_numerotes`) ;
2. chaque dossier à la racine de `scripts/` est un des six paquets partagés ou `phase(0|1|2a|2b|2c|3)` ;
3. chaque fichier de `etapes/`, de `workflows/`, de `regles/<profil>/` (sauf `profil.json`) et de `references/agents-des-workflows/` (sauf `regles-de-chaque-agent.md`) commence par un numéro de phase ; chaque dossier d'`assets/` aussi, sauf `icones` ;
4. **au moins deux mots** : le nom de chaque module de `scripts/` (hors `__init__.py`) contient un `_`, et le nom de chaque fichier d'`assets/<phase>-*/` contient un `-`. Ce seul point refuse tous les noms muets d'aujourd'hui : `etat`, `fiche`, `document`, `donnees`, `ensemble`, `copie`, `nom`, `html`, `doutes`, `son`, `modele`, `tour`, `lancement`, `flux`, `liste`, `audio`, `essai`, `rendu`, `report`, `serveur`, `garde`, `pied`, `fichiers`, `temps`, et les autres ;
5. **aucun doublon** : deux modules de `scripts/` n'ont jamais le même nom de fichier ; de même dans `assets/` ;
6. `test_aucun_nom_fourre_tout` inchangé.

7. **noms du dossier d'export** : chaque fichier écrit par la phase 3 dans le dossier d'export du cours d'essai a un nom fait par `phase3/dossier/nommer_fichiers_export.py`, avec un libellé de la table des types (section 4.6). Les libellés ne sont écrits que dans ce module. Seule exception : le contenu de `images/`.

Exception écrite dans le test : `assets/icones/<genre>.svg`. Le nom d'une icône est la clé `genre` d'un encadré, c'est une donnée.

### 3.2 Arborescence

**Paquets partagés.** `cours/` tiendrait environ dix-huit sujets. Il est coupé par sujet, pour que les deux contrats se voient dans les noms.

| Paquet | Sujet | Sert à |
|---|---|---|
| `socle/` | technique, sans rien savoir d'un cours | tous |
| `dossier_du_cours/` | identité du cours, sa fiche, le registre, où est chaque fichier | toutes les phases, sauf les modules de `phase3/` |
| `sources_du_cours/` | **contrat 1→2** : audio, diapos, images | phases 1 et 2 |
| `texte_de_travail/` | lots, marques, corrections, profil de règles | phase 2 |
| `pivot_du_cours/` | **contrat 2→3** : lire le pivot, son numéro de format | 2b, qui l'écrit, et phase 3 |
| `mise_en_forme/` | présenter un texte ou une personne, en HTML ou en Markdown | phases 2 et 3 |

Six paquets, et pas quatre : `mise_en_forme/` ne peut pas entrer dans un contrat (la page d'écoute en 2c et le PDF en 3 s'en servent tous deux), et `texte_de_travail/` doit rester fermé à la phase 3.

```
SKILL.md
credits.json
etapes/                              procédure du moteur, lue par l'orchestrateur
  0-preparer-le-cours.md  1-recuperer-les-sources.md  1-extraire-les-diapos.md
  2a-transcrire-l-audio.md  2a-repartir-les-videos.md  2a-rediger-les-lots.md
  2b-mener-la-relecture.md  2c-trancher-les-points.md
  3-exporter-le-cours.md
references/                          ce que le moteur doit savoir, hors règles d'écriture
  questions-de-depart.md  questions-des-exports.md
  installer-environnement.md
  formats/                           dossier-du-cours.md, fiche-du-cours.md, sources-du-cours.md (contrat 1→2),
                                     pivot-json.md (contrat 2→3), exports-json.md, texte-de-travail.md,
                                     corrections-jsonl.md, reglages-json.md
  plateformes/                       moodle.md, panopto.md, youtube.md, presse-papiers.md, autre-plateforme.md, regles-communes.md
  agents-des-workflows/              une consigne par agent de workflow (section 3.3)
  travailler-sans-workflow.md        lu seulement si l'outil Workflow manque (section 3.5)
  ecouter-sans-claude.md  reecrire-un-cours.md  repartir-les-cours.md
regles/                              ce qu'est un bon texte, et comment on le relit
  cours-ifsi/
    profil.json                      encadrés, légendes, seuils des contrôles
    2a-reperer-les-cours.md
    2a-rediger-1-situer.md  2a-rediger-2-ecrire.md  2a-rediger-3-mettre-en-valeur.md  2a-rediger-4-se-relire.md
    2b-relire-le-texte.md  2b-verifier-dans-des-sources.md
    2b-ecrire-le-resume.md  2b-relire-le-resume.md
    2c-integrer-les-retours.md
scripts/
  0-installer-environnement.py  0-suivre-cours.py
  1-recuperer-video.py  1-lire-documents.py  1-extraire-diapos.py  1-analyser-support.py
  2a-transcrire-audio.py  2a-repartir-cours.py  2a-decouper-lots.py
  2b-controler-lots.py  2b-reecouter-passages.py  2b-assembler-pivot.py
  2c-ecouter-cours.py  2c-trancher-doutes.py
  3-exporter-pdf.py  3-exporter-dossier.py
  socle/  dossier_du_cours/  sources_du_cours/  texte_de_travail/  pivot_du_cours/  mise_en_forme/
  phase0/                            état et installation de l'environnement
  phase1/recuperation/  phase1/diapos/  phase1/support/
  phase2a/transcription/  phase2a/repartition/  phase2a/lots/
  phase2b/controles/  phase2b/pivot/  phase2b/reecouter_passages.py
  phase2c/ecoute/  phase2c/noter_decisions.py
  phase3/markdown/  phase3/pdf/  phase3/dossier/
workflows/
  1-titrer-diapos.js  2a-repartir-cours.js
  2-produire-texte-du-cours.js  2-rediger-lots.js  2b-resumer-lots.js
  2c-reprendre-cours.js  3-exporter-cours.js
assets/
  2c-ecoute/…  3-pdf/mise-en-page.css  icones/
```

`assets/icones/` reste sans numéro : la page d'écoute et le PDF s'en servent, par `mise_en_forme/markdown_en_html.py`.

### 3.3 Correspondance ancien → nouveau

Chaque fichier a sa ligne. « coupé » : le fichier devient deux fichiers.

**Scripts d'entrée.**

| Ancien | Nouveau | Remarque |
|---|---|---|
| `0-installer-environnement.py` | `0-installer-environnement.py` | |
| `0-suivre-cours.py` | `0-suivre-cours.py` | affiche aussi `<regles>` et les exports voulus |
| `1-recuperer-video.py` | `1-recuperer-video.py` | reçoit `nettoyer` (vidéos), pris à `8-livrer-fichiers.py` |
| `1-lire-documents.py` | `1-lire-documents.py` | |
| `2-extraire-diapos.py` | `1-extraire-diapos.py` | ne lit plus les lots (ligne 35) : il demande à `dossier_du_cours` si la rédaction a commencé |
| `2-analyser-support.py` | `1-analyser-support.py` | |
| `3-transcrire-audio.py` | `2a-transcrire-audio.py` | sans la commande `relire` |
| `3-transcrire-audio.py relire` | `2b-reecouter-passages.py` | coupé |
| `3-repartir-cours.py` | `2a-repartir-cours.py` | |
| `4-decouper-en-lots.py` | `2a-decouper-lots.py` | |
| `5-controler-et-assembler.py controler`, `echantillon` | `2b-controler-lots.py` | coupé |
| `5-controler-et-assembler.py assembler` | `2b-assembler-pivot.py` | contrôle, puis écrit le pivot |
| `6-ecouter-et-corriger.py` | `2c-ecouter-cours.py` | |
| `6-trancher-doutes.py` | `2c-trancher-doutes.py` | |
| `7-creer-pdf.py` | `3-exporter-pdf.py` | lit le pivot |
| `8-livrer-fichiers.py livrer` | `3-exporter-dossier.py` | sans destination : le dossier d'export du cours ; avec : la livraison |
| nouveau | `0-migrer-cours.py` | passe un ancien cours au nouveau rangement (section 8) |

**Paquet `socle/`.**

| Ancien | Nouveau |
|---|---|
| `socle/chemins.py` | `socle/chemins_du_skill.py` |
| `socle/console.py` | `socle/console_du_script.py` |
| `socle/fichiers.py` | `socle/fichiers_de_donnees.py` |
| `socle/materiel.py` | `socle/carte_graphique.py` |
| `socle/noms.py` | `socle/nom_de_fichier_sur.py` |
| `socle/temps.py`, et `en_secondes` de `transcription/relecture.py` | `socle/horodatages_affiches.py` |

**Paquet `cours/`, coupé.**

| Ancien | Nouveau |
|---|---|
| `cours/dossier.py` (classe `Cours`) | `dossier_du_cours/chemins_du_cours.py` |
| `cours/dossier.py:12-16` (`fiche_du_cours`), `cours/creation.py` (`completer`) | `dossier_du_cours/fiche_du_cours.py` |
| `cours/creation.py` (`creer`, `dossier_libre`) | `dossier_du_cours/creer_cours.py` |
| `cours/registre.py` | `dossier_du_cours/registre_des_cours.py` |
| nouveau | `dossier_du_cours/exports_voulus.py` : lit et écrit `exports.json` (section 4.2) |
| nouveau | `dossier_du_cours/arborescence_du_cours.py` : périmètre et place du cours dans ce périmètre (section 4.6) |
| nouveau | `dossier_du_cours/migrer_ancien_rangement.py` (section 8) |
| `cours/verrous.py` | supprimé : `refuser_contenu_non_verifie` va dans `phase2a/lots/refuser_contenu_non_verifie.py`, les deux autres refus deviennent `phase2b/pivot/calculer_etat_provisoire.py` |
| `cours/fiche_technique.py` | `phase2b/pivot/choisir_champs_publics.py` |
| `cours/lots.py` | `texte_de_travail/joindre_lots.py` |
| `cours/parties.py` | `texte_de_travail/passages_par_diapo.py` |
| `cours/corrections.py` | `texte_de_travail/corrections_jsonl.py` |
| `redaction/marques.py`, et `ENCADRE_DOUTE` de `redaction/controles/doutes.py:9` | `texte_de_travail/marques_du_texte.py`. `ENCADRE_DOUTE` est supprimé au lot F (section 4.5) |
| `ecoute/blocs.py`, et `blocs_par_diapo` de `ecoute/donnees.py:10-28` | `texte_de_travail/blocs_modifiables.py` |
| `pdf/reperes.py` | supprimé : `regles/cours-ifsi/profil.json`, lu par `texte_de_travail/profil_de_regles.py` ; Écart et 🗣 dans `marques_du_texte.py` |
| `cours/personnes.py` | `mise_en_forme/personnes_du_cours.py` |
| `cours/extraits.py` | `mise_en_forme/origines_des_extraits.py` |
| `cours/relecture.py` | `mise_en_forme/mention_relecture_humaine.py` |
| `redaction/entete.py` | `mise_en_forme/entete_des_fichiers.py` |
| `pdf/contenu.py` | `mise_en_forme/markdown_en_html.py` ; `corps()` supprimé |
| `ecoute/serveur.py:166-169` (`audio_du_cours`) | `sources_du_cours/trouver_audio.py` |
| `diapos/extraction.py` (`nom_image`) | `sources_du_cours/nom_image_diapo.py` |
| `diapos/planches.py` | `sources_du_cours/planches_de_controle.py` |
| `recuperation/recadrage.py` | `sources_du_cours/recadrer_horodatages.py` |
| nouveau | `pivot_du_cours/lire_pivot.py` : lit le pivot, porte le numéro de format, refuse un format inconnu |

**Phase 0.**

| Ancien | Nouveau |
|---|---|
| `environnement/etat.py` | `phase0/etat_environnement.py` |
| `environnement/installation.py` | `phase0/installer_environnement.py` |

**Phase 1.**

| Ancien | Nouveau |
|---|---|
| `recuperation/documents.py` | `phase1/recuperation/extraire_texte_documents.py` |
| `recuperation/flux.py` | `phase1/recuperation/recuperer_piste.py` |
| `recuperation/liste.py` | `phase1/recuperation/lister_videos.py` |
| `recuperation/panopto.py` | `phase1/recuperation/lire_page_panopto.py` |
| `recuperation/panopto.js` | `phase1/recuperation/copier_page_panopto.js` |
| `recuperation/presse_papiers.py` | `phase1/recuperation/lire_presse_papiers.py` |
| `recuperation/sous_titres.py` (lecture) | `phase1/recuperation/lire_sous_titres.py`, qui écrit `sources/sous-titres.jsonl` ; coupé |
| `recuperation/sous_titres.py` (segments) | `phase2a/transcription/segments_depuis_sous_titres.py` |
| `recuperation/youtube.py` | `phase1/recuperation/acces_youtube.py` |
| `livraison/nettoyage.py` | `phase1/recuperation/supprimer_video.py` |
| `diapos/bandes.py` | `phase1/diapos/retirer_bandes_noires.py` |
| `diapos/calage.py` | `phase1/diapos/caler_instants_video.py` |
| `diapos/detection.py` | `phase1/diapos/detecter_changements_image.py` |
| `diapos/doublons.py` | `phase1/diapos/dedoublonner_diapos.py` |
| `diapos/extraction.py` (sauf `nom_image`) | `phase1/diapos/extraire_images_diapos.py` |
| `diapos/titres.py` | `phase1/diapos/titrer_diapos.py` |
| `diapos/video.py` | `phase1/diapos/lire_images_video.py` |
| `diapos/support/appariement.py` | `phase1/support/apparier_pages_captures.py` |
| `diapos/support/choix.py` | `phase1/support/choisir_page_ou_capture.py` |
| `diapos/support/comparaison.py` | `phase1/support/planches_de_comparaison.py` |
| `diapos/support/conversion.py` | `phase1/support/ouvrir_pages_support.py` |
| `diapos/support/remplacement.py` | `phase1/support/remplacer_captures.py` |

**Phase 2a.**

| Ancien | Nouveau |
|---|---|
| `transcription/audio.py` | `phase2a/transcription/lire_audio_pour_whisper.py` |
| `transcription/essai.py` | `phase2a/transcription/essayer_transcription.py` |
| `transcription/lancement.py` | `phase2a/transcription/lancer_transcription.py` |
| `transcription/modele.py` | `phase2a/transcription/modele_whisper.py` |
| `transcription/phrases.py` | `phase2a/transcription/recouper_en_phrases.py` |
| `transcription/reprise.py` | `phase2a/transcription/reprendre_transcription.py` |
| `transcription/tour.py` | `phase2a/transcription/attendre_tour_whisper.py` |
| `repartition/apercu.py` | `phase2a/repartition/apercu_de_video.py` |
| `repartition/composition.py` | `phase2a/repartition/composer_cours_reel.py` |
| `repartition/confirmation.py` | `phase2a/repartition/confirmer_contenu.py` |
| `repartition/recalage.py` | `phase2a/repartition/recaler_extraits.py` |
| `repartition/son.py` | `phase2a/repartition/reunir_audio_extraits.py` |
| `redaction/lots.py` | `phase2a/lots/decouper_en_lots.py` |

**Phase 2b.**

| Ancien | Nouveau |
|---|---|
| `transcription/relecture.py` (`relire`) | `phase2b/reecouter_passages.py` |
| `redaction/controles/diapos.py` | `phase2b/controles/controler_diapos.py` |
| `redaction/controles/doutes.py` | `phase2b/controles/controler_doutes.py` |
| `redaction/controles/ecarts.py` | `phase2b/controles/controler_ecarts.py` |
| `redaction/controles/ensemble.py` | `phase2b/controles/controler_lots_rediges.py` |
| `redaction/controles/longueurs.py` | `phase2b/controles/controler_longueurs.py` |
| `redaction/controles/nombres.py` | `phase2b/controles/controler_nombres.py` |
| `redaction/controles/oral.py` | `phase2b/controles/controler_marque_orale.py` |
| `redaction/echantillon.py` | `phase2b/controles/tirer_echantillon.py` |
| `redaction/assemblage.py` (réunir les lots) | `phase2b/pivot/assembler_pivot.py` ; coupé |
| `redaction/assemblage.py` (légende, fichiers Markdown) | `phase3/markdown/ecrire_fichiers_markdown.py` |

**Phase 2c.**

| Ancien | Nouveau |
|---|---|
| `redaction/decisions.py` | `phase2c/noter_decisions.py` |
| `ecoute/accueil.py` | `phase2c/ecoute/page_accueil_ecoutes.py` |
| `ecoute/avancement.py` | `phase2c/ecoute/avancement_des_ecoutes.py` |
| `ecoute/deplacement.py` | `phase2c/ecoute/deplacer_paragraphe.py` |
| `ecoute/donnees.py` (`donnees`) | `phase2c/ecoute/donnees_page_ecoute.py` |
| `ecoute/etat.py` | `phase2c/ecoute/etat_ecoute_json.py` |
| `ecoute/paragraphes.py` | `phase2c/ecoute/decouper_en_paragraphes.py` |
| `ecoute/raccourci.py` | `phase2c/ecoute/poser_raccourci_bureau.py` |
| `ecoute/rendu.py` | `phase2c/ecoute/bloc_en_html.py` |
| `ecoute/report.py` | `phase2c/ecoute/reporter_retours_ecoute.py` |
| `ecoute/serveur.py` | `phase2c/ecoute/serveur_page_ecoute.py` |

**Phase 3.**

| Ancien | Nouveau |
|---|---|
| `redaction/tableau.py` | `phase3/markdown/tableau_des_corrections.py` |
| `pdf/balises.py` | `phase3/pdf/briques_html.py` |
| `pdf/bilans.py` | `phase3/pdf/bilans_de_la_notice.py` |
| `pdf/document.py` | `phase3/pdf/composer_document_html.py` |
| `pdf/etapes.py` | `phase3/pdf/etapes_du_skill.py` |
| `pdf/fiche.py` | `phase3/pdf/fiche_technique_du_pdf.py` |
| `pdf/garde.py` | `phase3/pdf/page_de_garde.py` |
| `pdf/impression.py` | `phase3/pdf/imprimer_en_pdf.py` |
| `pdf/notice.py` | `phase3/pdf/notice_du_pdf.py` |
| `pdf/pied.py` | `phase3/pdf/bas_de_page.py` |
| `pdf/protection.py` | `phase3/pdf/proteger_par_mot_de_passe.py` |
| `pdf/sections.py` | `phase3/pdf/sections_du_pdf.py` |
| `livraison/copie.py` | `phase3/dossier/copier_dossier_export.py` |
| `livraison/nom.py` | `phase3/dossier/nommer_fichiers_export.py` : tous les noms du dossier d'export, et la table des types |
| nouveau | `phase3/dossier/lier_entrees_du_cours.py` : met les entrées du cours dans le dossier d'export |
| nouveau | `phase3/pdf/encadres_des_points_ouverts.py` : l'encadré Écart d'un point sans décision (section 4.5) |

**Page d'écoute** (`assets/ecoute/` → `assets/2c-ecoute/`). `ecoute/serveur.py:23` sert les fichiers par leur nom, et chaque module importe les autres par leur nom : les deux suivent.

| Ancien | Nouveau |
|---|---|
| `accueil.html`, `accueil.css` | `page-accueil.html`, `page-accueil.css` |
| `accueil.js` | `lister-cours-a-ecouter.js` |
| `ecoute.html`, `ecoute.css`, `ecoute.js` | `page-ecoute.html`, `page-ecoute.css`, `page-ecoute.js` |
| `avancement.js` | `afficher-avancement.js` |
| `blancs.js` | `montrer-blancs.js` |
| `bloc.js` | `creer-bloc-de-texte.js` |
| `champ.js` | `champ-de-correction.js` |
| `depart.js` | `demarrer-page.js` |
| `deplacement.js` | `deplacer-paragraphe.js` |
| `diapo.js` | `creer-diapo.js` |
| `dom.js` | `elements-de-page.js` |
| `enregistrement.js` | `enregistrer-corrections.js` |
| `etat.js` | `etat-partage-de-page.js` |
| `fin.js` | `finir-ecoute.js` |
| `lecteur.js` | `lecteur-audio.js` |
| `liste.js` | `liste-des-diapos.js` |
| `markdown.js` | `html-en-markdown.js` |
| `note.js` | `note-pour-claude.js` |
| `paragraphe.js` | `corriger-paragraphe.js` |
| `point.js` | `trancher-point.js` |
| `reperes.js` | `reperes-sur-la-barre.js` |
| `suivi.js` | `suivre-audio.js` |
| `temps.js` | `afficher-durees.js` |
| `assets/pdf/document.css` | `assets/3-pdf/mise-en-page.css` |
| `assets/icones/*.svg` (sept icônes) | même place, même nom : le nom est le `genre` de l'encadré |

**Étapes.**

| Ancien | Nouveau |
|---|---|
| `etapes/0-preparer.md` | `etapes/0-preparer-le-cours.md` |
| `etapes/1-recuperer.md` | `etapes/1-recuperer-les-sources.md` |
| `etapes/2-extraire-diapos.md` | `etapes/1-extraire-les-diapos.md` |
| `etapes/3-transcrire.md` | `etapes/2a-transcrire-l-audio.md` et `etapes/2a-repartir-les-videos.md` ; coupé |
| `etapes/4-rediger.md` | `etapes/2a-rediger-les-lots.md` |
| `etapes/5-relire.md` | `etapes/2b-mener-la-relecture.md`, sans les règles données aux sous-agents ; avec la table des niveaux |
| `etapes/6-trancher.md` | `etapes/2c-trancher-les-points.md`, de même |
| `etapes/7-creer-pdf.md`, `etapes/8-livrer.md` | `etapes/3-exporter-le-cours.md` |

**Consignes des agents de workflow** (`references/plusieurs-cours/` → `references/agents-des-workflows/`). Le dossier change de nom : ces agents servent dès un seul cours (section 3.5).

| Ancien | Nouveau | Agent |
|---|---|---|
| `preparer.md` | `2a-preparer-la-redaction.md` | dit où en est le cours, le découpe en lots |
| `enqueter.md` | `2b-enqueter-apres-relecture.md` | contrôles, sources, seconde écoute ; reçoit le texte de 5a et 5b d'`etapes/5-relire.md` |
| `finir.md` | `2b-finir-la-relecture.md` | derniers points du résumé, assemblage ; reçoit les points 3 et 4 de 5c |
| `integrer.md` | `2c-integrer-une-ecoute.md` | reporte les retours de la personne ; reçoit ce que 6b donne au sous-agent |
| `controler.md` | `2c-controler-apres-integration.md` | contrôle et assemble ; ne rend plus `pdf` ; reçoit les points 1 à 4 de 6c |
| `produire.md` | `3-exporter-un-cours.md` | PDF et dossier d'export |
| `regles.md` | `regles-de-chaque-agent.md` | lu par tous |
| nouveau | `1-titrer-les-diapos.md` | titre les diapos, choisit capture ou page (section 3.5) |

**Autres consignes.**

| Ancien | Nouveau |
|---|---|
| `references/redaction/1-situer-et-corriger.md` | `regles/cours-ifsi/2a-rediger-1-situer.md` |
| `references/redaction/2-rediger.md` | `regles/cours-ifsi/2a-rediger-2-ecrire.md` |
| `references/redaction/3-mettre-en-valeur.md` | `regles/cours-ifsi/2a-rediger-3-mettre-en-valeur.md` |
| `references/redaction/4-se-relire.md` | `regles/cours-ifsi/2a-rediger-4-se-relire.md` |
| `references/relecture-complete.md` | `regles/cours-ifsi/2b-relire-le-texte.md` |
| `references/sources-externes.md` | `regles/cours-ifsi/2b-verifier-dans-des-sources.md` |
| `references/ecrire-le-resume.md` | `regles/cours-ifsi/2b-ecrire-le-resume.md` |
| `references/relire-le-resume.md` | `regles/cours-ifsi/2b-relire-le-resume.md` |
| `references/integrer-les-retours.md` | `regles/cours-ifsi/2c-integrer-les-retours.md` |
| `references/reperer-les-cours.md` | `regles/cours-ifsi/2a-reperer-les-cours.md` |
| `references/questions.md` | `references/questions-de-depart.md` (le cours, les sources, le texte) et `references/questions-des-exports.md` (emplacement, PDF) ; coupé. Le premier renvoie au second : la personne reçoit toujours un seul questionnaire |
| `references/installation.md` | `references/installer-environnement.md` |
| `references/plusieurs-cours.md` | supprimé : « Avant » et « Lancer » vont dans `etapes/2a-rediger-les-lots.md`, « Le résultat » dans `etapes/2b-mener-la-relecture.md` |
| nouveau | `references/travailler-sans-workflow.md` (section 3.5) |
| `references/ecouter-sans-claude.md` | même nom |
| `references/reecrire-un-cours.md` | même nom |
| `references/repartir-les-cours.md` | même nom |
| `references/formats/corrections-jsonl.md` | même nom, coupé : le format y reste ; quand écrire un doute ou un écart va dans `regles/cours-ifsi/2a-rediger-1-situer.md` |
| `references/formats/infos-json.md` | `references/formats/fiche-du-cours.md`, avec une colonne « écrit par » |
| `references/formats/fiche-technique-json.md` | `references/formats/pivot-json.md` |
| `references/formats/dossier-du-cours.md` | même nom, récrit |
| `references/formats/reglages-json.md` | même nom |
| nouveau | `references/formats/sources-du-cours.md`, `references/formats/exports-json.md`, `references/formats/dossier-d-export.md` (noms, types, qui lit quoi : section 4.6), `references/formats/sources-consultees-json.md` (section 6), `references/formats/texte-de-travail.md` (les marques `{{diapo N}}`, `[⚠ à vérifier, h:mm:ss]`, 🗣, encadrés) |
| `references/plateformes/autre.md` | `references/plateformes/autre-plateforme.md` |
| `references/plateformes/moodle.md`, `panopto.md`, `youtube.md`, `presse-papiers.md`, `regles-communes.md` | mêmes noms : le nom d'une plateforme se comprend seul |

**Workflows.**

| Ancien | Nouveau |
|---|---|
| `workflows/repartition.js` | `workflows/2a-repartir-cours.js` |
| `workflows/texte.js` | `workflows/2-rediger-lots.js` (rédaction, puis relecture par Opus ; lancé par le suivant) |
| `workflows/resume.js` | `workflows/2b-resumer-lots.js` (lancé par le suivant) |
| `workflows/plusieurs-cours.js` | `workflows/2-produire-texte-du-cours.js` : « plusieurs » serait trompeur, il sert dès un cours |
| nouveau | `workflows/1-titrer-diapos.js` |
| `workflows/reprise.js` (Intégrer, Contrôler) | `workflows/2c-reprendre-cours.js` ; coupé |
| `workflows/reprise.js` (Produire) | `workflows/3-exporter-cours.js` |

Hors du skill : `docs/generer.py:36-39` et `docs/textes.py:4` importent `pdf.*` ; ils suivent. `tests/test_*.py` gardent un fichier par paquet, au nom du paquet (`test_phase1_diapos.py`, `test_pivot_du_cours.py`, …). `conception/architecture.md` et les recettes sont récrites au dernier lot.

### 3.4 Qui peut importer ou lire quoi

| Qui | Peut importer | Peut lire dans le dossier du cours | Peut y écrire |
|---|---|---|---|
| `socle/` | bibliothèque standard, `socle` | rien | rien |
| `dossier_du_cours/` | `socle` | `fiche.json`, `exports.json`, et l'ancien `travail/infos.json` ; il sait où est chaque fichier | `fiche.json`, `exports.json` |
| `sources_du_cours/` | `socle`, `dossier_du_cours` | `sources/`, `images/` | `sources/`, `images/` |
| `texte_de_travail/` | `socle`, `dossier_du_cours` | `travail/lots/`, et `regles/<profil>/profil.json` dans le skill | `travail/lots/` |
| `pivot_du_cours/` | `socle` | le fichier pivot qu'on lui donne | rien |
| `mise_en_forme/` | `socle` | les images qu'on lui désigne | rien |
| `phase0/` | bibliothèque standard, `socle` | rien | rien |
| `phase1/` | `socle`, `dossier_du_cours`, `sources_du_cours`, `phase1` | `fiche.json`, `sources/` | `sources/`, `images/` |
| `phase2a/` | les mêmes sauf `phase1`, plus `texte_de_travail`, `mise_en_forme`, `phase2a` | `fiche.json`, `sources/`, `images/`, `travail/` | `travail/`, `transcription-brute.md` |
| `phase2b/` | les mêmes, plus `pivot_du_cours`, `phase2b` | les mêmes | `travail/`, `pivot.json` |
| `phase2c/` | les mêmes, plus `phase2c` | les mêmes | `travail/` |
| `phase3/` | `socle`, `pivot_du_cours`, `mise_en_forme`, `phase3` | `pivot.json` et les fichiers qu'il désigne | le dossier d'export du cours, la destination demandée |
| script d'entrée `N-…` | ce que la phase N peut importer, plus `dossier_du_cours` | — | — |
| workflows | rien | rien | rien |

- **`exports.json` et les phases.** Seuls `dossier_du_cours/exports_voulus.py` et les scripts d'entrée `3-…` le connaissent. Le script d'entrée lit les exports voulus et les donne aux modules de `phase3/`, qui ne lisent que le pivot. Ni la phase 2 ni le pivot ne savent quels exports existent.
- **Exception connue** : la répartition (2a) crée le dossier d'un cours recomposé, avec son `sources/`. Elle le fait par `dossier_du_cours/creer_cours.py` et `sources_du_cours/`, sans importer `phase1`.

**Test « frontière »**, dans `tests/test_depot.py`, qui remplace `test_les_dependances_vont_dans_un_seul_sens` :
1. les imports de chaque module et de chaque script d'entrée suivent la table (lecture par `ast`, comme aujourd'hui) ;
2. aucune chaîne de caractères d'un module de `phase3/`, de `pivot_du_cours/` ou de `mise_en_forme/` ne contient `travail`, `infos.json`, `fiche.json`, `exports.json`, `lots`, `ecoute.json` ;
3. aucune chaîne d'un module de `phase1/` ne contient `lots`, `redige`, `pivot` ;
4. aucune chaîne d'un module de `phase2a/`, `phase2b/`, `phase2c/`, `texte_de_travail/` ou `pivot_du_cours/` ne contient `exports.json` ni un libellé de la table des types de la section 4.6, « PDF transcrit » par exemple (un nouvel export ne touche que la phase 3) ;
5. aucune chaîne d'un module de `scripts/` ne contient un mot d'encadré d'un `profil.json` ni un nom de fichier de `regles/` (frontière moteur, règles) ;
6. aucun message d'erreur d'un module ne cite un script d'entrée ;
7. **pivot public** : le pivot du cours d'essai n'a aucune clé `accord`, `exports`, `pdf`, `livres`, `logo`, et aucune valeur qui soit un chemin absolu ou une adresse en `.m3u8` ; son dossier d'export ne contient que les fichiers listés en 4.6, et `pivot.json` n'a pas les noms des fichiers exportés.

Jusqu'au lot du rangement, le test travaille d'après une table « module actuel → phase ». Ce qui existe entre dans une liste d'exceptions, chacune avec le lot qui la retire. Une exception devenue inutile fait échouer le test.

### 3.5 Les workflows et leur voie de repli

| Workflow | Lancé par | Agents | Ce qu'il rend |
|---|---|---|---|
| `1-titrer-diapos.js` | l'agent principal, avant la rédaction | un par vidéo | titres posés, images retirées, pages ou captures choisies, cas à décider |
| `2a-repartir-cours.js` | l'agent principal | un par groupe de vidéos | les cours réels à proposer |
| `2-produire-texte-du-cours.js` | l'agent principal, **dès un cours** | Préparer, Enquêter, Finir, et les deux suivants | cours assemblés, points, ce qu'il faut redire |
| `2-rediger-lots.js`, `2b-resumer-lots.js` | le précédent, jamais l'agent principal | rédacteurs et relecteurs | lots à refaire |
| `2c-reprendre-cours.js` | l'agent principal, **dès un cours** | Intégrer, Contrôler | points, questions, état du pivot |
| `3-exporter-cours.js` | l'agent principal | un par cours | PDF, dossier d'export |

Un workflow lancé par un autre ne peut pas en lancer à son tour (`conception/architecture.md:104`) : `2-rediger-lots.js` et `2b-resumer-lots.js` restent donc au second rang, et aucun autre workflow ne les enveloppe.

**1. Un cours seul passe par les mêmes workflows que plusieurs.**
- `etapes/2a-rediger-les-lots.md` devient : vérifier que la répartition est faite, lancer `2-produire-texte-du-cours.js` avec un à dix cours. `etapes/2b-mener-la-relecture.md` devient : la table des niveaux, lire le résultat, relancer une fois les échecs, dire le bilan. `etapes/2c-trancher-les-points.md` garde la page d'écoute et les réponses de la personne, puis lance `2c-reprendre-cours.js`.
- **Où va le texte qui quitte les étapes, sans copie.** La procédure de 5a, 5b et 5c va dans les consignes des agents qui la font (`2b-enqueter-apres-relecture.md`, `2b-finir-la-relecture.md`). Celle de 6b et 6c va dans `2c-integrer-une-ecoute.md` et `2c-controler-apres-integration.md`. Ces consignes ne renvoient plus à une étape. Une seule y renvoie encore, `3-exporter-un-cours.md` (ex-`produire.md:5-6`), qui suit `etapes/3-exporter-le-cours.md` : la règle « ne faire que la partie nommée » de `regles.md:9` y passe. Les règles d'écriture, elles, sont déjà parties dans `regles/<profil>/` (lot C).
- **Ce qui reste à l'agent principal** : les questions, la page d'écoute, les conflits à régler avec la personne, le bilan, le lancement des exports.
- **Un cours déjà entamé à la main** au-delà de la rédaction se finit à la main, comme aujourd'hui (`references/plusieurs-cours.md:8`) : le workflow ne sait pas où une enquête faite à la main s'est arrêtée. La règle va dans `travailler-sans-workflow.md`.
- **La réécriture d'un ancien cours** garde ses sous-agents (`references/reecrire-un-cours.md:9`) : choix assumé, inchangé. Elle renvoie à `travailler-sans-workflow.md` pour la liste des consignes du rédacteur.

**2. `1-titrer-diapos.js`.**
- Un agent par vidéo. Il lance `1-analyser-support.py remplacer` si un support est donné, regarde les planches `support-NN.png`, choisit page ou capture, puis lit les planches `planche-NN.png`, donne les titres et retire ce qui n'est pas une diapo (`null`).
- **Modèle et effort : `sonnet`, `medium`.** Lire un titre sur une image et comparer deux images côte à côte ne demande pas de raisonnement long, et l'agent ne tranche pas les cas douteux. C'est un pari : l'essai du lot H compare ses titres à ceux d'un cours déjà fait. S'ils sont moins bons, passer à `opus`.
- **Retour** : `{diapos, titrees, retirees: [n], pages: [n], captures: [n], a_decider: [{n, raison}], signaler: [texte]}`.
- **Consigne** : un seul fichier, `references/agents-des-workflows/1-titrer-les-diapos.md`. Elle reprend le texte d'`etapes/2-extraire-diapos.md:14-22`, qui quitte l'étape. **Elle relève du moteur**, pas du profil : la phase 1 ne lit rien de la phase 2, et le profil est choisi pour la rédaction. Si un profil futur demande d'autres règles pour les images (une démonstration filmée), elle passera alors dans le profil.
- **Ce que l'agent signale au lieu de décider.** Une annotation de l'intervenant, un chiffre ou un texte modifié depuis : il garde la capture, comme la règle d'aujourd'hui le dit, et le met dans `signaler`. Une différence dont il ne sait pas dire si elle compte : il garde la capture et la met dans `a_decider`. Aucune page ne correspond, ou le nombre de diapos paraît faux (seuil de détection) : `signaler`. Il ne relance pas la détection : elle reste à l'agent principal.
- **Quand.** Avant la rédaction, car les numéros sont ensuite figés. Pour une vidéo au titre suspect, les titres se donnent tout de suite (l'aperçu de la répartition s'en sert, `repartition/apercu.py`), mais le support attend : on relance le workflow sur le cours recomposé, avec le support (`etapes/2-extraire-diapos.md:8`). Un support reçu après la rédaction se pose de même ; l'agent ne change alors que les images, aucun numéro.
- Il ne lit rien de la phase 2 : ni lots, ni transcription. Le test le vérifie sur son prompt.

**3. `references/travailler-sans-workflow.md`.**
- Lu seulement si l'outil Workflow manque ou est désactivé. Chaque étape y renvoie en une ligne.
- Une section par workflow : quels sous-agents lancer, avec quel modèle, quelle consigne (les mêmes fichiers que les agents du workflow), dans quel ordre, combien à la fois.
- Il garde les consignes de secours : « Opus indisponible », « aucun sous-agent disponible », `"relecture_modele": "aucune"` et les dix passages de l'échantillon (`etapes/5-relire.md:28,71`, `etapes/4-rediger.md:47`).
- La règle de `conception/architecture.md:105` (« l'étape garde toujours une voie avec des sous-agents ») devient : « chaque workflow a sa voie de repli, écrite dans `references/travailler-sans-workflow.md` et nulle part ailleurs ». Un test vérifie que chaque fichier de `workflows/` y est cité.

**Workflows écartés.**
- Recherche de sources par plusieurs agents en parallèle : une source hors des réglages attend l'accord de la personne (`references/sources-externes.md:25`), et l'enquêteur doit garder le cours entier en tête.
- Whisper : c'est un script, et une seule transcription tourne à la fois sur la machine (`transcription/tour.py`).
- Les questions : un workflow ne peut rien demander à la personne (`conception/architecture.md:103`).
- L'écoute humaine : c'est la personne qui agit, dans une page, sans Claude.

## 4. Contrats de données

### 4.1 Le dossier d'un cours

```
<cours>/
  fiche.json              identité, droits, périmètre, réglages des phases 1 et 2, avancement (ex-travail/infos.json)
  exports.json            exports voulus, dossier d'export, livraisons : phase 3 seulement, jamais copié
  sources/                contrat 1→2, écrit par la phase 1
    audio.<ext>  video*.<ext>  sous-titres.jsonl  ressource.md
    support/<fichiers d'origine>  documents/<fichiers d'origine>  sous-titres-origine.<ext>
    diapos.json  horodatages.json  captures/  pages/  planche-NN.png  support-NN.png
  images/                 une image par diapo, écrit par la phase 1
  travail/                privé à la phase 2
    transcription.json  segments.jsonl  lots/NN.md, NN.redige.md, NN.resume.md, NN.corrections.jsonl
    sources-consultees.json  ecoute.json  retours.md
  transcription-brute.md  écrit en 2a, pour lire tout de suite ce qui a été dit
  pivot.json              contrat 2→3, écrit par 2b et refait après 2c
```

- **Le dossier d'export n'est pas dans le dossier du cours.** Il est sous une racine des exports, à part (section 4.6). La raison est mesurée : pour qu'un fichier au nom long s'ouvre, son dossier ne doit pas dépasser 246 caractères, et des dossiers de cours en font jusqu'à 249 ; un navigateur n'imprime pas non plus dans un dossier trop long. La personne l'a confirmé. Dans ce plan, `export/` désigne ce dossier d'export du cours, où qu'il soit.
- `dossier_du_cours/chemins_du_cours.py` est le seul fichier qui connaît ces chemins. **Il ne lit que ce rangement.** Devant un dossier à l'ancien rangement (`travail/infos.json` sans `fiche.json`), ou devant une migration interrompue, il refuse et dit de lancer la migration (section 8). Aucune double lecture ne reste dans le code.
- **La phase 1 garde les fichiers d'origine.** Aujourd'hui elle ne garde que le texte des documents (`recuperation/documents.py:44-52`), les images des pages du support (`diapos/support/remplacement.py:28-33`) et les passages des sous-titres (`recuperation/sous_titres.py:63-85`). Ensuite elle met aussi le fichier reçu dans `sources/support/`, `sources/documents/` ou `sources/sous-titres-origine.<ext>` : par un lien physique s'il est sur le même disque, sinon par une copie. Pour YouTube, c'est le fichier de sous-titres tel qu'il a été reçu. L'adresse du flux, elle, n'est jamais gardée : c'est un moyen d'accès, pas une entrée.

### 4.2 La fiche du cours et les réglages

`fiche.json` reste un seul fichier à plat pour l'identité et les phases 1 et 2 : le couper davantage multiplierait les lectures à changer, sans gain pour les frontières. `references/formats/fiche-du-cours.md` dit, champ par champ, qui l'écrit et qui le lit. `sources_externes` et `ecoute_humaine` disparaissent : `niveau` les remplace (section 6).

| Champs de `fiche.json` | Écrit par | Lu par |
|---|---|---|
| identité et droits (`id`, `perimetre`, `titre`, UE, `intervenants`, `auteurs_support`, `organisme`, `lien`, `date_video`, `partage`, `accord`, `realise_par`, `logo`, `extraits`, `manques`) | phase 0, la personne | 1, 2 |
| `duree`, `date_acces`, `ressource` | phase 1 | 2 |
| `profil`, `modele`, `niveau`, `contenu_verifie`, `repartie_dans`, `reecoute_a_faire` | phases 0 et 2 | phase 2 |
| `redaction_modele`, `redaction_effort`, `relecture_modele`, `resume_modele`, `relecture_humaine` | phase 2 | phase 2 |

La phase 2b choisit, champ par champ, ce qui passe de la fiche au pivot (section 4.4). La phase 3 ne lit jamais `fiche.json`.

**Les réglages de la phase 3 sortent de la fiche**, dans `<cours>/exports.json` :

```json
{"pdf": "protégé", "dossier": "<dossier d'export de ce cours>", "livraisons": ["<fichier ou dossier livré ailleurs>"]}
```

- `pdf` (absent, `"oui"` ou `"protégé"`) et `livraisons` remplacent `pdf` et `livres` de `travail/infos.json`. `dossier` est écrit au premier export.
- **Qui l'écrit.** À la création du cours, les réponses de `references/questions-des-exports.md` sont données sous la clé `exports`. `dossier_du_cours/creer_cours.py` les recopie dans `exports.json` sans regarder ce qu'elles contiennent. Ensuite, seuls les scripts `3-…` y écrivent : `3-exporter-dossier.py` note une livraison.
- **Qui le lit.** Les scripts d'entrée `3-…`, par `dossier_du_cours/exports_voulus.py`. La migration écrit ce fichier pour les anciens cours : aucune lecture de secours. `0-suivre-cours.py` l'affiche aussi, pour que l'orchestrateur sache quoi lancer.
- **Ce fichier ne quitte pas la machine** : il contient des chemins. Il est à la racine du cours, jamais dans le dossier d'export.
- Ajouter un export ajoute une clé à ce fichier et une question à `questions-des-exports.md`. Ni `fiche.json`, ni le pivot, ni un script de la phase 2 ne changent.

`~/.transcription-cours-video/reglages.json` ne change pas.

### 4.3 Contrat 1→2 : `sources/`

Décrit dans `references/formats/sources-du-cours.md`. La phase 2 n'a besoin que de :
- un audio, `sources/audio.<ext>` (obligatoire) ;
- `sources/diapos.json`, liste de `{n, debut, titre, image, texte, support}` ; absente ou vide pour un audio sans image : le texte est alors coupé en parties, ce que le code sait déjà faire (`ecoute/report.py:139`, unité « partie ») ;
- `images/…`, désignées par `diapos.json` ;
- `sources/ressource.md`, texte extrait des documents donnés, s'il existe ;
- `sources/sous-titres.jsonl`, s'ils existent : 2a les prend au lieu de lancer Whisper.

Une nouvelle source est finie quand elle a écrit ces fichiers, et rangé les fichiers d'origine qu'elle a reçus (section 4.1). La phase 2 ne lit pas les fichiers d'origine : elle les liste dans le pivot, pour la phase 3.

### 4.4 Contrat 2→3 : `pivot.json`

**Le pivot est un produit de la phase 2, pas la source de vérité.** La vérité du texte reste `travail/lots/` : c'est là que rédacteurs, relecteurs, page d'écoute et reprise écrivent. `2b-assembler-pivot.py` refait le pivot en entier à chaque fois. Conséquences :
- personne ne modifie le pivot à la main, et aucune migration de pivot n'existera jamais : on le refait ;
- l'écoute (2c) et la reprise ne lisent pas le pivot ; elles finissent par l'assemblage, comme aujourd'hui ;
- la phase 3 ne peut pas vérifier que le pivot est à jour. C'est la phase 2 qui le garantit : `lever`, `reprendre` et toute commande qui change un lot disent de relancer l'assemblage (elles le disent déjà), et `reprendre` compare la date des retours à celle du pivot au lieu de celle de `texte-redige.md` (`ecoute/report.py:21-24`).

**Le pivot ne contient que ce qui peut sortir de la machine.** Il part de la liste de `cours/fiche_technique.py:13-19`, qui choisit déjà les champs un par un, et de la règle écrite à la fin de `references/formats/fiche-technique-json.md` : ni `accord`, ni chemin de la machine.

| Champ de la fiche | Dans le pivot | Raison |
|---|---|---|
| `accord` | **non** | état de l'autorisation, exclu exprès aujourd'hui |
| `logo`, `fichier`, `dossier` d'un extrait, `livres` | **non** | chemins de la machine. `fichier` est réduit à son nom (`fiche_technique.py:35-36`). Le logo est copié dans `images/` et désigné là |
| `pdf`, `livraisons` | **non** | réglages de la phase 3 (`exports.json`) |
| `modele`, `contenu_verifie`, `reecoute_a_faire` | **non** | réglages de la phase 2. Leur effet se lit dans `etat` |
| `lien` | oui | l'adresse de la page, donnée par la personne. Aucun script n'écrit une adresse de flux dans la fiche (cherché : aucune occurrence de `m3u8` dans `scripts/`). Dans les 141 cours, c'est l'adresse d'une page Panopto. Le test « pivot public » refuse une adresse en `.m3u8` |
| `partage`, `realise_par`, `date_acces`, `ressource`, `manques` | oui | déjà dans `fiche-technique.json`, et imprimés dans le PDF (`pdf/fiche.py:29-42`). Ils décrivent le document et ses conditions de partage |
| `materiel`, `appareil`, `calcul_s`, `langue`, `mots` | oui | déjà dans `fiche-technique.json` : comment le calcul a été fait, sans chemin |

Un consommateur n'a donc rien de privé à retirer. Il choisit seulement ce qu'il affiche.

Exemple, inventé et raccourci :

```json
{
  "format": 1,
  "id": "panopto:0a1b2c3d",
  "profil": "cours-ifsi",
  "etat": {
    "version": "provisoire",
    "raisons": ["2 points à trancher", "écoute humaine prévue, pas faite"],
    "assemble_le": "2026-12-25T10:12+01:00",
    "relecture_ia": "claude-opus-5",
    "relecture_humaine": null,
    "points_ouverts": 2,
    "niveau": 3
  },
  "outil": {"outil": "transcription-cours-video", "version": "0.12.0", "auteur": "…", "licence": "MIT", "depot": "…"},
  "cours": {"titre": "Exemple de cours", "type": "CM", "numero": "4", "semestre": "3", "ue_numero": "2.11",
            "ue_nom": "…", "intervenants": [{"nom": "Dr Exemple"}], "auteurs_support": [], "organisme": "…",
            "perimetre": "IFSI",
            "arborescence": [{"court": "S3", "long": "S3"}, {"court": "UE 2.11", "long": "UE 2.11 …"}, {"court": "CM 4", "long": "CM 4 Exemple de cours"}],
            "date_video": "2026-11-03", "duree": 5400, "lien": "https://…/Viewer.aspx?id=…", "partage": "…",
            "realise_par": "…", "extraits": [], "manques": []},
  "transcription": {"logiciel": "faster-whisper", "modele": "large-v3-turbo", "date": "2026-11-04", "mots": 15200},
  "redaction": {"redaction_modele": "…", "relecture_modele": "…", "resume_modele": "…", "lots": 6},
  "verification": {"sources": [{"titre": "…", "lien": "https://…"}],
                   "sources_consultees": [{"titre": "…", "origine": "réglages", "points_cherches": 4, "points_trouves": 0}]},
  "reperes": [
    {"genre": "savoir", "mot": "À savoir", "sens": "l'intervenant l'a demandé lui-même"},
    {"genre": "ecart", "mot": "Écart", "sens": "ce qui a été dit ou mal entendu, ce que dit la diapo ou une source, et ce qui est retenu"}
  ],
  "fichiers": {"audio": "sources/audio.m4a", "video": ["sources/video-1.mkv"], "support": [{"fichier": "sources/support/diapos.pdf", "nom_d_origine": "diapos.pdf"}],
               "documents": [], "sous_titres": null, "texte_des_documents": "sources/ressource.md",
               "transcription": "transcription-brute.md", "logo": null},
  "resume": "## Traitement\n\n- 5 mg deux fois par jour\n",
  "diapos": [
    {
      "n": 1, "titre": "Dose", "debut": 0, "image": "images/001_00-00-00_dose.png",
      "support": {"fichier": "diapos.pdf", "page": 3},
      "parties": ["Traitement"],
      "texte": "On donne **5 mg** deux fois par jour.\n\n🗣 **À savoir** La dose est à connaître.",
      "points": [{"t": 12.4, "type": "doute", "etat": "ouvert", "sujet": "dose", "entendu": "5 mg",
                  "justification": "…", "recommandation": "…", "decision": null,
                  "sources": [{"titre": "…", "page": "p. 12", "lien": "https://…", "apport": "…"}]}],
      "paroles": [[0, 9.2, "On donne 5 mg deux fois."]]
    }
  ],
  "corrections": [{"t": 3.0, "type": "correction", "sujet": "…", "origine": "…", "correction": "…",
                   "justification": "…", "decision": null, "sources": [], "ecart_source": null}]
}
```

- `texte` est le Markdown du texte de travail pour cette diapo, marques `{{diapo N}}` retirées, marques `[⚠ à vérifier, h:mm:ss]` gardées tant que le point est ouvert. `parties` donne les titres `##` qui s'ouvrent à cette diapo.
- `reperes` réunit les encadrés du profil et celui du moteur (Écart). Un export reconnaît un encadré à un paragraphe qui s'ouvre par un `mot` en gras. Il n'a aucun mot en dur. L'encadré Écart d'un point **ouvert** n'est jamais dans le texte : l'export le fabrique à partir de `points` (section 4.5).
- **Un point est rangé dans sa diapo**, avec ses `sources`. Chaque source donne son titre, sa page, son lien et son `apport` : ce qu'elle dit sur ce point, en une phrase (section 4.6). Un export a donc tout ce qu'il faut pour le montrer à la diapo. `corrections`, à la racine, garde la liste entière pour le tableau. Le pivot n'a pas de table `complements`.
- `verification.sources` garde son sens : les sources citées. `sources_consultees` est nouveau (section 6).
- `cours.perimetre` et `cours.arborescence` disent où le cours se range. `dossier_du_cours/arborescence_du_cours.py` les calcule à chaque assemblage (section 4.6).
- `points[].etat` vaut `ouvert`, `maintenu` (décision « doute maintenu ») ou `tranché`.
- `cours`, `transcription`, `redaction`, `verification`, `outil` reprennent les clés de `fiche-technique.json`, sans en ajouter.
- `fichiers` désigne toutes les entrées du cours, par des chemins relatifs au dossier du cours. Un type qui peut avoir plusieurs fichiers est une liste.
- **Le pivot ne dit rien des exports** : ni lesquels sont voulus, ni lesquels ont été faits, ni leurs noms.
- Les contrôles de `phase2b/controles/` passent avant : avec une erreur « À CORRIGER », aucun pivot n'est écrit.

**Version et évolution**, dans `references/formats/pivot-json.md`, seul domicile du format :
- ajouter une clé ne change pas `format` ; un lecteur ignore les clés qu'il ne connaît pas ;
- renommer, retirer une clé ou changer son sens ajoute 1 à `format`, avec une ligne d'historique dans ce fichier ;
- le skill n'écrit que le dernier format ; `pivot_du_cours/lire_pivot.py` refuse un pivot d'un format qu'il ne connaît pas et dit de relancer l'assemblage ;
- un test compare un pivot d'essai à la liste des clés du fichier de format.

### 4.5 Provisoire ou définitif

`etat.version` est **calculé** par `phase2b/pivot/calculer_etat_provisoire.py`, jamais choisi.

| Condition | Effet |
|---|---|
| `relecture_modele` absent | aucun pivot : c'est le seul refus qui reste avant tout export. « aucune » reste permis si Opus est indisponible, comme aujourd'hui, et le document le dit |
| un point ouvert, à tout niveau | `provisoire` |
| des retours de la page d'écoute pas reportés | `provisoire` |
| `reecoute_a_faire` (section 6) | `provisoire` |
| niveau 2 ou 3, et écoute du cours pas finie | `provisoire` |
| sinon | `definitif` |

Chaque raison est écrite dans `etat.raisons`. La section 6 donne l'état de chaque cas, niveau par niveau.

- **Rien n'est tranché à la place de la personne** (règle 5 de `SKILL.md`). Dans le pivot, le texte garde sa marque « ⚠ à vérifier » avec la minute, et le point est dans `points` avec `etat: "ouvert"`.
- **Retours d'écoute pas reportés** : l'export provisoire part des fichiers tels qu'ils sont, et le dit dans `raisons`.
- **Ce que chaque export montre** : le PDF porte « Version provisoire » sur la page de garde, un bandeau en tête de la fiche technique avec les raisons, et la mention dans le bas de chaque page (`pdf/pied.py`). Les Markdown qui portent « (provisoire) » le disent dans leur en-tête. « Données du cours » le dit dans `etat`.
- **Le nom le dit aussi** : « (provisoire) » suit le type, dans le dossier d'export comme dans une livraison (section 4.6).
- `3-exporter-pdf.py` et `3-exporter-dossier.py` reçoivent `--definitif` : ils refusent alors un pivot provisoire et affichent ses raisons. L'étape de livraison finale s'en sert.

**Un seul encadré : « Écart », avant et après la décision.** Décidé par la personne : pour un lecteur, un doute et un écart sont la même chose. Aujourd'hui il y a deux encadrés, écrits dans le texte après la décision : « Doute », violet (`assets/pdf/document.css:142`), pour un doute maintenu, et « Écart », rose (`:143`), pour un point tranché dont la source change un fait (`conception/decisions/2026-12-25-encadre-ecart.md`). Aucun rendu n'existe pour un point ouvert : le PDF est refusé (`pdf/document.py:57-62`).

Ensuite, un seul titre, « Écart », une seule couleur, le rose de `.ecart`, bord plein. Ni violet, ni pointillé, ni titre « à trancher ». L'état se lit dans le texte, pas dans la couleur :

| Cas | Première ligne | Dernière ligne | Qui l'écrit |
|---|---|---|---|
| point ouvert, type `ecart` | « **Écart** : à l'oral : … » | « Pas de décision humaine prise. » | la phase 3, depuis `points` ; version provisoire seulement |
| point ouvert, type `doute` | « **Écart** : mal entendu : … » | « Pas de décision humaine prise. » | de même |
| tranché, `ecart_source` vrai | « **Écart** : à l'oral : … », pour les deux types : après la décision, on sait ce qui a été dit | ce qui est retenu, et par qui, comme aujourd'hui | l'agent qui intègre la décision, dans le lot |
| doute maintenu | « **Écart** : mal entendu : … » | « Doute maintenu : » et la raison | de même |

- **Entre les deux**, une ligne par élément : ce que dit la diapo, puis ce que dit chaque source (son `apport`, son titre, sa page, son lien ; pour un cours sans `apport`, la `justification` entière), puis le conseil s'il y en a un (`recommandation`). L'apport d'une source est donc toujours à la diapo.
- **Forme dans le texte** : celle d'aujourd'hui (`references/redaction/3-mettre-en-valeur.md:20-22`), sans ligne vide, avec deux règles de plus, demandées par la personne. `pdf/contenu.py:51` met déjà chaque ligne de l'encadré Écart sur sa ligne, et `ENCADRE_ECART` ne change pas.

```
**Écart** : à l'oral : **5 mg**.
HAS, Titre complet de la recommandation, 2023, p. 12 : **10 mg**.
Retenu par Camille Exemple : **5 mg**, conforme à l'oral.
```

  - **La valeur qui diffère est en gras** sur chaque ligne : dose, durée, seuil, terme ou négation. Quelques mots, jamais la phrase entière.
  - **La source est nommée par son titre complet**, copié du champ `titre` (organisme, titre, année), puis la page. « HAS, 2023 » ne suffit pas : cet organisme publie beaucoup de documents la même année. La règle d'aujourd'hui ne demande que « organisme, année, page » (`3-mettre-en-valeur.md:12`) : elle change. Le lien suit quand il existe. Le titre ne compte pas dans la limite de 50 mots.
  - **Encadré d'un point ouvert**, fabriqué par la phase 3 : le gras de la source vient d'`apport`, où l'agent l'écrit. Ce qui a été entendu (`origine`) est en gras s'il tient en 8 mots, sinon il reste sans gras : 457 points sur 886 dépassent 8 mots. Un ancien cours sans `apport` n'a pas de gras sur la ligne de la source.
  - **Contrôle** : un encadré Écart sans le `titre` d'une source de son point est signalé, sans bloquer.
  - **Les 13 encadrés existants** (six lots) n'ont pas de gras, et abrègent souvent le titre. Un agent de génération les reprend une fois, après la migration : deux-points après « à l'oral », gras sur la valeur, titre complet pris dans `sources`, aucun autre mot changé. Il montre les 13 avant et après à la personne.
- **Les deux types restent dans les données** (`type: doute | ecart`). Pour un doute, on ne sait pas ce qui a été dit : il porte la marque ⚠, il est réécouté par Whisper puis par la personne. Pour un écart, l'audio est clair, et c'est le fond qui se décide. Seul l'affichage dans les documents est réuni. La page d'écoute garde les deux mots (`assets/ecoute/point.js:64`, `reperes.js:13,28`) : c'est là que la personne agit, et elle n'agit pas de la même façon.
- **Quand il y a un encadré, après la décision** : la règle du 25 décembre reste. Un encadré seulement si `ecart_source` est vrai, ou si le doute est maintenu. Une source qui confirme sans rien changer n'en fait pas.
- **Point ouvert : qui, où.** La phase 3 seule, dans `phase3/pdf/encadres_des_points_ouverts.py`, à partir des `points` du pivot dont `etat` vaut `ouvert`. L'encadré n'est jamais écrit dans les lots, ni dans le texte du pivot. Il est placé juste après le paragraphe qui porte le point. Un doute a sa marque ⚠ dans le texte. Un écart n'en a pas toujours : il est alors placé d'après sa minute, parmi les paroles de la diapo, et à défaut à la fin de la diapo.
- **Comment il disparaît.** Il n'est écrit nulle part. Quand la personne tranche, le point quitte l'état `ouvert` : l'export suivant ne le fabrique plus. Un export définitif n'a donc aucun encadré « Pas de décision humaine prise. ».
- **Dans « Cours complet rédigé » aussi.** Un point ouvert y a le même encadré, en Markdown, à la même place. Sans lui, une dose douteuse passerait pour sûre chez un outil qui ne lit que ce fichier. C'est la phase 3 qui l'ajoute en écrivant le fichier. Le détail de chaque point est dans « Corrections et doutes ». Le site affiche les points à sa façon, à leur diapo, d'après `points` et leurs `sources`.
- **Le résumé ne change pas** : pas d'encadré, et ❓ au début de la puce d'un doute maintenu. L'icône `assets/icones/doute.svg` reste pour ce ❓.
- **Légende et notice** : une seule ligne, « Écart », qui dit les trois fins possibles. La ligne « Doute » part (`pdf/reperes.py:11`, `LEGENDE_DOUTE` de `redaction/assemblage.py:18`).

**Comment le contrôle compte, sans confondre.** Aujourd'hui `controles/doutes.py:20-22` compte les `**Doute**` contre les décisions « doute maintenu », et `controles/ecarts.py:10` compte les `**Écart**` contre les points tranchés avec `ecart_source` (`cours/corrections.py:33-35`, qui exclut déjà les doutes maintenus). Ensuite, un seul contrôle lit chaque paragraphe `**Écart**` d'un lot et regarde sa dernière ligne :
- elle commence par « Doute maintenu : » : il en faut autant que de décisions « doute maintenu » ;
- sinon : il en faut autant que de points tranchés avec `ecart_source` vrai ;
- elle dit « Pas de décision humaine prise. » : erreur, cet encadré ne s'écrit jamais dans un lot ;
- un paragraphe `**Doute**` : erreur, avec le message « écrire un encadré Écart ».
`controler_doutes` ne garde que les marques ⚠.

**Tout ce qui lit ou écrit `**Doute**`** (relevé par `grep`). Compté par la session qui coordonne dans les 48 cours rédigés : 13 encadrés `**Écart**`, aucun `**Doute**`. Aucun encadré Doute n'est donc à reprendre.

| Fichier | Ce qui change |
|---|---|
| `references/redaction/3-mettre-en-valeur.md:11-13,17-22` | la règle `**Doute** :` part ; la règle `**Écart** :` reçoit les deux premières lignes, les deux fins, la valeur en gras, le titre complet de la source, et un second exemple |
| `references/integrer-les-retours.md:35,37` | « impossible à savoir » : un encadré Écart qui finit par « Doute maintenu : » ; les sources se prennent dans `apport` |
| `references/ecrire-le-resume.md:33-34` | un doute maintenu se reconnaît à la dernière ligne de son encadré Écart |
| `references/sources-externes.md:57` | inchangé : rien n'entre dans le texte avant la décision. À relire pour le mot « Doute » |
| `etapes/6-trancher.md:61`, `etapes/7-creer-pdf.md:21` | le contrôle cité est le nouveau |
| `scripts/redaction/controles/doutes.py:9,20-22` | `ENCADRE_DOUTE` et son compte partent |
| `scripts/redaction/controles/ecarts.py:8-13` | le compte en deux, décrit plus haut |
| `scripts/redaction/controles/nombres.py:40-41` | à relire : les nombres d'un encadré « Doute maintenu » suivent maintenant la règle des encadrés Écart |
| `scripts/redaction/marques.py:9` | `ENCADRE_ECART` inchangé : il prend déjà tout le paragraphe |
| `scripts/pdf/reperes.py:11-12,37` | ligne et mot « Doute » retirés, ligne « Écart » récrite ; au lot C ils sont dans `profil.json` et dans les repères du moteur |
| `scripts/redaction/assemblage.py:18` | `LEGENDE_DOUTE` récrite : « Encadré Écart qui finit par « Doute maintenu », ou ❓ dans le résumé » |
| `scripts/redaction/decisions.py:13` | inchangé : il nomme le type du point à la personne |
| `assets/pdf/document.css:142`, `assets/ecoute/ecoute.css:164` | règle `.doute` retirée, si plus rien ne la porte |
| `assets/ecoute/point.js:64`, `reperes.js:13,28` | inchangés : la page d'écoute garde les deux mots |
| `tests/test_pdf.py:162-168`, `tests/test_redaction.py:62` | récrits avec un encadré Écart « Doute maintenu » |
| `docs/generer.py:120`, `docs/textes.py:123`, `docs/style.css:84`, `docs/index.html` | l'exemple « Doute » devient un encadré Écart ; page régénérée |

- **Lot F.** Décision datée `conception/decisions/<date>-un-seul-encadre-ecart.md`. Elle modifie celle du 25 décembre sur un point : l'encadré Écart existe aussi avant la décision, fabriqué par l'export.

**Règles et refus à changer.**

| Aujourd'hui | Ensuite |
|---|---|
| `SKILL.md:40`, règle 6 : relecture par Opus « avant tout PDF et toute livraison » | « avant tout export, même provisoire » |
| `SKILL.md:41`, règle 7 : pas de PDF avec un point ouvert ; ni PDF ni livraison avec des retours pas reportés | « Pas d'export définitif tant qu'un point reste à trancher ou que des retours ne sont pas reportés. Un export provisoire le dit sur chaque page. » |
| `cours/verrous.py:10-14`, `refuser_ecoute_en_attente` | une raison de `provisoire` |
| `pdf/document.py:57-62` : quatre refus avant la mise en page | supprimés : la phase 3 lit `etat` ; les contrôles restent en 2b |
| `cours/verrous.py:17-23`, `refuser_sans_relecture` | reste un refus, en 2b, à l'écriture du pivot |
| `livraison/copie.py:39,42` | `--definitif` |
| `livraison/copie.py:24-33` : retire un PDF livré sous un ancien nom | étendu à tous les fichiers : section 4.6, « Un nom qui change » |
| `etapes/6-trancher.md:3`, `etapes/7-creer-pdf.md` | récrits dans `etapes/2c-trancher-les-points.md` et `etapes/3-exporter-le-cours.md` |
| `workflows/reprise.js:53-54` : la reprise demande à l'agent contrôleur si un PDF est voulu, s'arrête « à trancher » s'il reste un point **et** qu'un PDF est voulu, et s'arrête « mot de passe à taper » si le PDF est protégé | coupé. `2c-reprendre-cours.js` ne sait plus rien du PDF : il rend `points`, `questions` et l'état du pivot, et s'arrête là. `3-exporter-cours.js` fait la suite (ex-« Produire »), pour les cours que l'orchestrateur lui donne. Son agent lit les exports voulus, et rend « mot de passe à taper » pour un PDF protégé |
| décision « bandeau sans relecture » du 25 décembre | inchangée : le bandeau rouge reste réservé aux textes sans relecture humaine. Le bandeau « provisoire » est un second bandeau, au-dessus. Une décision datée le note |

**Un comportement change avec la coupe de la reprise.** Aujourd'hui, un cours sans PDF voulu est livré par la reprise même avec un point ouvert (`reprise.js:52-53`). Ensuite, la reprise s'arrête toujours après le contrôle. L'orchestrateur lance `3-exporter-cours.js` : avec `definitif: true` pour les cours sans point ni question, et sans cela seulement si la personne demande un export provisoire. `etapes/2c-trancher-les-points.md` le dit.

### 4.6 Le dossier d'export

Écrit par `3-exporter-dossier.py <cours> [<destination>] [--pdf-seul] [--definitif]`. Format décrit dans `references/formats/dossier-d-export.md`, son seul domicile.

**Où il est.** Sous une racine des exports, à part des dossiers de cours, donnée par les réglages (clé `exports` de la règle d'`emplacements`, sinon question 5). Elle doit être sur le même disque que les dossiers de cours, hors synchronisation. **La question 5 propose une racine courte par défaut** : un dossier `Cours exportés` à la racine du disque des cours. Le chemin du dossier d'export d'un cours est noté dans son `exports.json`, et `0-suivre-cours.py` l'affiche.

```
<racine des exports>/IFSI/S3/UE 2.11/CM 4/
  IFSI - S3 - UE 2.11 Pharmacologie et thérapeutiques - CM 4 Médicaments du tube digestif - Données du cours.json
  … - PDF transcrit (provisoire).pdf
  … - Cours complet rédigé (provisoire).md
  … - Corrections et doutes (provisoire).md
  … - Résumé du cours (provisoire).md
  … - Transcription brute non corrigée.md
  … - Support de cours.pdf
  … - Audio du cours.m4a
  … - Vidéo du cours.mkv
  images/001_00-00-00_titre-de-la-diapo.png
```

**Le nom d'un fichier** : `<périmètre> - <arborescence> - <type>[ (provisoire)].<ext>`.

**Table fermée des types.** Elle est écrite une seule fois, dans `phase3/dossier/nommer_fichiers_export.py`, avec ses libellés. La personne peut encore changer un libellé : une ligne à changer. Ajouter un export ajoute une ligne.

| Clé stable | Libellé dans le nom | Extension | Ce que c'est | « (provisoire) » |
|---|---|---|---|---|
| `donnees` | Données du cours | `.json` | le pivot, plus les noms des fichiers de ce dossier | non : son nom doit rester fixe, l'état est dedans |
| `pdf` | PDF transcrit | `.pdf` | le document mis en page | oui |
| `texte` | Cours complet rédigé | `.md` | la version finale du cours, diapo par diapo, avec ses encadrés. Aucun tableau de corrections ni de doutes | oui |
| `corrections` | Corrections et doutes | `.md` | ce qui a été corrigé, tranché, ou reste ouvert | oui |
| `resume` | Résumé du cours | `.md` | le résumé | oui |
| `transcription` | Transcription brute non corrigée | `.md` | ce que Whisper a entendu, sans correction | non : elle ne change pas avec les décisions |
| `support` | Support de cours | celle d'origine | le support donné par l'intervenant | non |
| `documents` | Document complémentaire | celle d'origine | tout autre document donné pour ce cours | non |
| `texte_des_documents` | Texte extrait des documents | `.md` | le texte tiré du support et des documents, page par page | non |
| `sous_titres` | Sous-titres d'origine | celle d'origine | les sous-titres reçus avec la vidéo | non |
| `audio` | Audio du cours | celle d'origine | l'enregistrement | non |
| `video` | Vidéo du cours | celle d'origine | la vidéo, si elle a été gardée | non |
| `images` | dossier `images/` | | une image par diapo | non |

- **« (provisoire) »** n'est porté que par ce qui change quand la personne tranche : le PDF, le cours complet, le résumé, les corrections et doutes.
- **Plusieurs fichiers du même type** : un numéro après le libellé, dans l'ordre où ils ont été donnés (« Support de cours 1 », « Support de cours 2 »). Un seul fichier : pas de numéro.
- **Nom d'origine** : il n'est pas dans le nom du fichier. Il est gardé dans « Données du cours » (`nom_d_origine`), et dans `sources/` où le fichier garde son nom.
- **Les images** gardent leur sous-dossier et leur nom actuel, qui porte déjà le numéro, la minute et le titre de la diapo. C'est la seule exception à la règle. Raisons : le Markdown les désigne par `images/<nom>`, et le changer changerait chaque lien du texte ; il y en a des dizaines par cours ; elles ne se donnent jamais seules ; le préfixe ajouterait plus de 100 caractères à un nom qui en fait jusqu'à 67.

**Le périmètre** est le grand ensemble où se range le contenu : « IFSI », « PSE », « Conférences ». Ce n'est pas le profil de règles : le profil dit comment écrire, le périmètre dit où ranger. Deux périmètres peuvent partager un profil.
- **Aujourd'hui il n'existe dans aucun champ.** `infos.json` a `semestre`, `ue_numero`, `ue_nom`, `type`, `numero`, `titre`, `organisme`, `diplome`. « IFSI » n'apparaît que dans les chemins de la règle d'`emplacements`.
- **Où il se déclare.** Champ `perimetre` de `fiche.json`. Il vient de la règle d'`emplacements` qui s'applique au cours, qui reçoit deux clés (`references/formats/reglages-json.md`) :

```json
{"pour": "cours de l'IFSI", "dossier": "…", "dossier_final": "…", "exports": "<racine des exports>",
 "perimetre": "IFSI",
 "arborescence": [{"court": "S{semestre}"},
                  {"court": "UE {ue_numero}", "long": "UE {ue_numero} {ue_nom}"},
                  {"court": "{type} {numero}", "long": "{type} {numero} {titre}"}]}
```

- **L'arborescence dépend du périmètre, sans code.** Chaque élément a une forme courte, pour les dossiers, et une forme longue, pour les noms de fichiers. Les accolades nomment des champs de la fiche. Un autre périmètre est une autre règle dans les réglages : aucun fichier du skill ne change. Sans règle : la personne donne le périmètre à la question 5, et l'arborescence est `{type} {numero} {titre}`.
- **Un champ inconnu disparaît**, comme dans `livraison/nom.py:6-17`, dont cette fonction part. 42 cours sur 141 n'ont pas de `numero`. Un élément réduit à son seul type (« CM ») prend alors le titre, coupé à 30 caractères, pour que le dossier reste distinct.
- **Qui calcule.** `dossier_du_cours/arborescence_du_cours.py` lit la fiche et la règle, et rend la liste. L'assemblage la met dans le pivot. La phase 3 ne lit donc ni la fiche ni les réglages. `nommer_fichiers_export.py` joint, coupe, et ajoute le type : c'est la seule fonction qui fabrique un nom.

**Longueur des chemins.** Mesuré sur les 141 cours, avec le périmètre « IFSI », sans aucune coupe :

| Mesure | Valeur |
|---|---|
| chemin du dossier d'un cours aujourd'hui | jusqu'à 249 caractères : le titre y est deux fois |
| nom de fichier complet | jusqu'à 173 |
| ce nom placé dans le dossier du cours | jusqu'à 422 ; 117 cours sur 141 dépassent 259 |
| dossiers d'un cours sous la racine des exports (`IFSI/S3/UE 2.11/CM 4`) | jusqu'à 25 caractères avec un numéro, 52 sans numéro |
| ce nom dans ce dossier d'export, racine de 67 caractères | jusqu'à 276 ; 2 cours sur 141 dépassent 259 |
| le même, racine de 50 caractères ou moins | aucun cours ne dépasse 259 |
| ce nom dans le dossier final des réglages (124 caractères), en PDF seul | environ 19 cours dépassent 259 |

**Essai fait sur cette machine**, `LongPathsEnabled` à 1, disque C: :

| Outil | Résultat |
|---|---|
| Python (lire, écrire, lien physique, copier, renommer), node, PowerShell | réussi à 446 caractères |
| Explorateur | voit un fichier de 446 caractères |
| Notepad++ par double-clic | 251 : réussi. 301 : réussi, Windows lui passe le nom court du fichier (`T300NN~1.JSO`). 431 : échec, le dossier lui-même est trop long |
| Foxit PhantomPDF par double-clic | 250 : réussi. 300 : réussi par le nom court. 430 : n'ouvre rien |
| Edge et Chrome, `--print-to-pdf` | échec si la page ou le PDF est dans un dossier de 332 caractères ; réussi dans un dossier court |

Conclusion : un nom de fichier peut faire dépasser 259 caractères au chemin. C'est la longueur du **dossier** qui compte : Windows donne à chaque fichier un nom court de 12 caractères, et un programme ancien ouvre le fichier par `<dossier>\<nom court>`.

La règle a cinq parts.
1. **Le dossier d'export sort du dossier du cours**, sous une racine courte, dans des dossiers aux formes courtes (`IFSI/S3/UE 2.11/CM 4`). Deux cours qui donnent le même dossier : le second reçoit « (2) » (7 cas sur 141). Les dossiers sont déjà au plus court sans perdre le sens : périmètre, semestre, numéro de l'UE, type et numéro du cours. Ce qui reste à raccourcir est la racine : avec la racine proposée, le chemin le plus long des 141 cours fait environ 230 caractères, et aucun fichier ne dépend du nom court.
2. **Dans le dossier d'export, deux limites, vérifiées à chaque écriture** : dossier + 13 ≤ 259 (le `\` et les 12 caractères du nom court), et nom de fichier ≤ 255. **Aucun titre n'est coupé.** Hors limite, la fonction refuse et donne les longueurs : il faut une racine plus courte. Avec les 141 cours, la racine peut faire jusqu'à 194 caractères.
3. **Le volume donne-t-il des noms courts ?** Ce n'est pas toujours le cas (autre disque, clé, partage réseau). À la première écriture dans un dossier, la fonction demande à Windows le nom court du fichier écrit. S'il n'y en a pas, ce dossier suit la règle 4.
4. **Livré ailleurs** (clé, dossier synchronisé, autre ordinateur), le nom court peut manquer : le chemin complet reste limité à 259 caractères. Si le nom dépasse, la fonction coupe le titre à la fin d'un mot et met « … », sans descendre sous 40 caractères. Si cela ne suffit pas, elle retire le nom de l'UE et garde son numéro. Le périmètre, le semestre, le type, le numéro et le type d'export ne sont jamais coupés. Si cela ne suffit toujours pas, elle refuse et donne les longueurs. Tous les fichiers d'un cours ont le même préfixe : il est calculé une fois, avec le libellé le plus long.
5. **Le PDF est imprimé dans un dossier temporaire court, puis copié.** `produire` le fait déjà en entier (`pdf/impression.py:89-106`) : la page et le PDF sont dans le dossier temporaire pour les deux impressions, et seule la copie finale écrit à la destination. La phase 3 passe toujours par `produire`. `imprimer` (`:47-58`) imprime là où on lui dit : hors de `produire`, seul le site l'appelle (`tools/exporter.py:439`), et il ne fera plus de PDF. Sans navigateur, `7-creer-pdf.py:41` laisse `document.html` dans le dossier du cours, à imprimer à la main : cela ne change pas.

Deux effets du nom court, quand un chemin dépasse 259 (2 cours avec une racine de 67 caractères, aucun avec la racine proposée) : le programme affiche le nom court dans son titre, et l'extension y est réduite à trois lettres (`.json` devient `.JSO`).

- **Unicité.** 140 noms distincts pour 141 cours : deux cours ont le même semestre, la même UE, le même numéro et le même titre. Dans le dossier d'export, chacun a son dossier. Dans une livraison au même endroit, le second est refusé, comme aujourd'hui (`livraison/copie.py:46-47`) : il faut compléter le titre ou le numéro.
- **Livré ailleurs**, le dossier porte la forme courte du dernier élément (« CM 4 »), pas le nom long : le nom long est déjà dans chaque fichier, et le répéter dépasse la limite. Le nom est recalculé pour la destination, selon la règle 4 : il peut y être plus court.
- **Caractères.** Les caractères interdits sous Windows deviennent des espaces, comme aujourd'hui (`livraison/nom.py:16`). Un nom ne finit ni par un point ni par une espace. Les accents sont gardés, en forme composée (NFC).
- **Adresses web.** Le site ne met pas ces noms dans ses adresses : il garde ses propres adresses, faites de l'identifiant du cours et de la clé du type. Il donne le nom lisible comme nom du fichier téléchargé.

**Comment un outil trouve un fichier.** Jamais en devinant un nom.
- Il cherche, dans le dossier d'export du cours, le seul fichier qui finit par ` - Données du cours.json`. Ce suffixe est fixe : c'est le contrat.
- Ce fichier est le pivot, où la phase 3 remplace `fichiers` par les noms de ce dossier, sous les clés stables de la table :

```json
"fichiers": {"pdf": {"nom": "… - PDF transcrit (provisoire).pdf", "version": "provisoire", "protege": false},
             "texte": {"nom": "… - Cours complet rédigé (provisoire).md", "version": "provisoire"},
             "support": [{"nom": "… - Support de cours.pdf", "nom_d_origine": "diapos.pdf"}],
             "video": [{"absent": "supprimée à la demande de la personne"}],
             "audio": {"nom": "… - Audio du cours.m4a"}, "images": "images/"}
```

- `pivot.json`, lui, ne connaît aucun de ces noms. `3-exporter-pdf.py` et `3-exporter-dossier.py` mettent chacun cette liste à jour : l'ordre où on les lance ne compte pas.

**Un nom qui change** (titre, UE ou numéro corrigé ; provisoire devenu définitif).
- Avant d'écrire, la phase 3 lit la liste `fichiers` de l'ancien « Données du cours ». Elle retire les fichiers de cette liste qui ne sont plus produits sous ce nom. **Elle ne touche à aucun fichier qui n'est pas dans cette liste** : un fichier posé là par la personne reste.
- Le PDF définitif retire ainsi le PDF provisoire, et l'inverse si le cours redevient provisoire.
- Un PDF plus ancien que le pivot est retiré, en le disant : il ne dit plus la même chose que les données.
- Pour une livraison, la liste est `livraisons` dans `exports.json`. C'est le mécanisme d'aujourd'hui (`livraison/copie.py:24-33`), étendu du PDF à tous les fichiers.
- Si le dossier lui-même change (numéro corrigé), le dossier d'export est renommé, et `exports.json` suit.

**Toutes les entrées du cours y sont.** Relevé dans le code de la phase 1 et dans les 141 dossiers.

| Entrée | Gardée aujourd'hui | Dans `sources/` | Dans le dossier d'export |
|---|---|---|---|
| audio (141 cours) | `travail/audio.m4a` | `audio.<ext>` | Audio du cours, lien physique |
| vidéo (138 cours, 30 Go) | `travail/video-N.mkv`, sauf si la personne l'a fait supprimer (question 6) | `video*.<ext>` | Vidéo du cours, lien physique |
| support de l'intervenant | **non** : son nom dans `diapos.json`, et une image par page dans `travail/pages/` | `support/<nom d'origine>` | Support de cours |
| autres documents donnés | **non** : leur texte seul, dans `travail/ressource.md` | `documents/<nom d'origine>` | Document complémentaire |
| texte tiré de ces fichiers | `travail/ressource.md` | `ressource.md` | Texte extrait des documents |
| sous-titres (aucun des 141 cours) | **non** : leurs passages seuls, dans `segments.jsonl` | `sous-titres-origine.<ext>` | Sous-titres d'origine |
| ce que Whisper a entendu | `transcription-brute.md`, `segments.jsonl` | — (phase 2) | Transcription brute non corrigée ; les paroles horodatées sont dans Données du cours |
| adresse de la page | champ `lien` | fiche | `cours.lien`, dans Données du cours |
| réponses de la personne (titre, UE, intervenants, partage) | `infos.json` | fiche | `cours.*`, dans Données du cours |
| logo | chemin dans les réglages | — | copié dans `images/` |
| captures de la vidéo, pages du support en image | `travail/captures/`, `travail/pages/` | `captures/`, `pages/` | non : elles se refont depuis la vidéo et le support, et l'image retenue est dans `images/` |

**Restent dehors** : `accord` ; tout chemin de la machine ; l'adresse du flux ; `exports.json` ; les fichiers de travail de la phase 2 (lots, relectures) ; et les **sources externes**. Une source externe est citée dans `verification` par son titre, sa page et son lien. Elle n'est jamais copiée, et le chemin d'un dossier de collèges (`ou`, dans les réglages) ne sort pas.

**Fichiers lourds.**
- Audio et vidéo sont des **liens physiques** vers `sources/` : aucune place prise en plus, aucune copie. Si le disque ne le permet pas (autre disque, clé en exFAT, partage réseau), l'audio est copié, parce que le site en a besoin. La vidéo n'est pas copiée : « Données du cours » la note `absent`, avec la raison. `--copier-la-video` force la copie.
- Un lien physique est le même fichier sous deux noms. Aucun script de la phase 3 n'ouvre ces fichiers en écriture. Supprimer le dossier d'export ne supprime pas l'audio : il reste dans `sources/`.
- **Dossier synchronisé** (Google Drive, OneDrive) : chaque lien y serait envoyé comme un fichier entier. La racine des exports reste donc en local, comme le dossier de travail (question 5).
- **Avec une destination**, c'est la livraison d'aujourd'hui (`etapes/8-livrer.md`) : une copie, sans audio ni vidéo, avec « Données du cours » en plus. `--complet` y met tout. La destination est notée dans `exports.json`.
- Le dossier contient des œuvres d'autrui (audio, vidéo, images, support) : `cours.partage` dit à quelles conditions elles se partagent. Ce champ s'imprime tel quel dans le PDF, pour tous les cours, y compris les 4 dont il porte une phrase de confidentialité : ils ont les mêmes droits que les autres.

**Les quatre Markdown et le PDF.**

| Fichier | Contenu |
|---|---|
| Cours complet rédigé | seulement la version finale du cours, avec ses encadrés, dont l'encadré Écart, qui dit la décision prise ou le doute maintenu. Aucun tableau de corrections ni de doutes. Dans une version provisoire : un encadré Écart par point ouvert, qui finit par « Pas de décision humaine prise. » (section 4.5) |
| Résumé du cours | le résumé |
| Corrections et doutes | le tableau d'aujourd'hui (`corrections.md`) : ce qui a été corrigé, tranché, ou reste ouvert |
| Transcription brute non corrigée | ce que Whisper a entendu |

- **Le PDF réunit** le cours, le résumé, les corrections et doutes. **Il se fabrique depuis le pivot, comme les Markdown, et non depuis les Markdown.** Modifier un `.md` du dossier d'export ne change donc pas le PDF, et la modification est perdue à l'export suivant. Une correction se fait par la page d'écoute ou par une demande à Claude, puis par un nouvel export.
- **« Ne rien ajouter » reste vrai** (`references/redaction/2-rediger.md:14`). Une « Précision de … » ajoutée par la personne reste dans le cours, à sa place, marquée comme telle (`references/integrer-les-retours.md:32`). Elle ne vient pas d'une source.

**Ce que disent les sources, à la diapo.**
- **Les sources servent à corriger.** La recherche ne porte que sur les doutes, les écarts et les termes techniques absents des diapos (`references/sources-externes.md:3`). Leur apport est donc toujours attaché à un point, et un point a sa diapo. Il s'affiche là, dans l'encadré Écart, avant comme après la décision (section 4.5).
- **Une source qui confirme sans rien changer** ne fait pas d'encadré (décision du 25 décembre). Elle reste dans « Corrections et doutes », sur la ligne du point.
- **Ce qui manque aujourd'hui.** Ce que dit la source est écrit dans `justification`, sur une ligne ajoutée aux lignes déjà là (`references/sources-externes.md`, partie « Noter »). Rien ne sépare cette ligne de celles qui parlent de la diapo ou de l'audio, et avec deux sources on ne sait pas laquelle dit quoi.
- **Un champ est ajouté : `apport`, dans chaque élément de `sources`.** Une phrase reformulée, la valeur en gras : ce que cette source dit sur ce point. L'agent qui vérifie l'écrit là, au lieu de l'ajouter à `justification`. `references/formats/corrections-jsonl.md` et la consigne `2b-verifier-dans-des-sources.md` changent. Ce n'est pas un nouveau type de ligne. Aucun long passage recopié : ce sont des œuvres d'autrui.
- **Les 48 cours déjà rédigés** n'ont pas `apport`. L'encadré et le tableau donnent alors la `justification` entière du point. Rien n'est deviné.
- **Compléter le cours par les sources** est autre chose : c'est le niveau 4, pas construit (section 7).

**Quel fichier sert à qui.**

| Fichier | À quoi il sert | Une personne | Générateur de cartes | Site de la promo |
|---|---|---|---|---|
| PDF transcrit | lire, imprimer, partager | **oui** | non | publié tel quel, jamais refait |
| Cours complet rédigé | le texte du cours, à lire ou à donner à une IA | oui | **oui** : c'est le texte de la source. Ses encadrés disent ce qu'une source externe a changé, voir plus bas | non |
| Résumé du cours | réviser vite | oui | au choix | non : le résumé est dans Données du cours |
| Corrections et doutes | savoir ce qui a été changé, et ce qui reste incertain | oui | non : il contient la version fausse entendue | non : de même |
| Transcription brute non corrigée | vérifier ce qui a été dit | rarement | **jamais** : elle contient les erreurs | non |
| Support de cours | les diapos d'origine | oui | **oui** : c'est le PDF du cours | non |
| Document complémentaire, Texte extrait des documents | ce qui a été donné en plus | oui | au choix | non |
| Audio du cours | réécouter | oui | non | **oui** |
| Vidéo du cours, Sous-titres d'origine | revoir | oui | non | non |
| `images/` | les diapos, une par une | avec le Markdown | pour les cartes à image | **oui** |
| Données du cours | tout le cours en données : titre, UE, état, texte par diapo, points avec leurs sources, paroles, noms des fichiers | non | pour le titre, l'UE, `etat` et les noms | **oui** : c'est sa seule source de texte |

**Les sources et le générateur de cartes, sans faire deux fois le travail.** Le générateur cherche déjà lui-même dans les collèges : `perimetres/ifsi/7-extraire-passages-colleges.py` écrit `refs/extraits.md`. Les encadrés Écart de « Cours complet rédigé » ne remplacent pas cette recherche. Ils lui donnent des pistes, à la diapo : telle source, tel chapitre, telle page. Le générateur relit la source à cet endroit et prend son propre extrait. Une carte tirée de ce que dit une source cite la source, jamais l'intervenant.

Vérifié dans le code des deux consommateurs :

| Consommateur | Ce qu'il lit aujourd'hui | Ce qui change pour lui |
|---|---|---|
| Site (`ifsi-psl-cours/tools/exporter.py`) | neuf modules du skill importés (`:75-85`), `travail/infos.json`, lots, `diapos.json`, `segments.jsonl`, `ecoute.json`, `audio.*`, `document.pdf` ; il refait le PDF à sa façon (`:391-441`) | il lit Données du cours, `images/`, l'audio et le PDF. Il met lui-même le Markdown en HTML, ce qu'il prenait au skill (`:285`). Il ne refait plus de PDF |
| Générateur de cartes (`flashcards-generator-skill`) | rien du skill : aucun script n'y lit une transcription (cherché dans `commun/` et `perimetres/`). Il attend un PDF de cours, et des `texte/<source>.md` avec un titre par page ou par repère de temps (`commun/fichiers.md:18,50`) | il prend le Support de cours comme PDF et le Cours complet rédigé comme texte. Il lit les encadrés des sources comme des pistes. Il ne lit ni « Corrections et doutes » ni la transcription brute |

## 5. Profils de règles

**Un profil** est un dossier `regles/<profil>/` : les consignes que lisent les agents, et `profil.json`.

```json
{
  "nom": "Cours IFSI ou faculté",
  "encadres": [{"mot": "À savoir", "genre": "savoir", "sens": "l'intervenant l'a demandé lui-même", "dit_par_nature": true},
               {"mot": "À retenir", "genre": "savoir", "ancien": true}],
  "legendes": {"oral": "…", "valeur": "…"},
  "a_savoir": ["…"],
  "seuils": {"mots_par_paragraphe": 60, "part_minimale_de_l_oral": 0.25, "oral_sur_la_diapo": 0.6}
}
```

**Commun à tous les profils** (moteur) : le format du texte de travail (`references/formats/texte-de-travail.md`) : `{{diapo N}}`, `[⚠ à vérifier, h:mm:ss]`, 🗣, la forme d'un encadré, l'encadré Écart, `NN.corrections.jsonl`. Aussi : les contrôles de `phase2b/controles/`, qui prennent leurs seuils et leurs mots dans le profil, les rôles (qui rédige, qui relit, quel modèle), et les règles jamais négociables de `SKILL.md`.

**Propre à un profil** : comment rédiger, quoi mettre en valeur, les encadrés autres qu'Écart, le résumé, comment relire, comment intégrer les retours, quelles sources externes sont fiables, comment reconnaître un cours dans une vidéo.

**Choix.** Champ `profil` de `fiche.json`, `cours-ifsi` par défaut. Tant qu'un seul profil existe, aucune question n'est posée. La recette « ajouter un profil » dit d'ajouter la question.

**Comment les agents reçoivent les consignes, sans que le moteur les connaisse.**
- Le moteur connaît seulement des **rôles** : `2a-reperer-les-cours`, `2a-rediger-1-situer`, `2b-relire-le-texte`, `2b-verifier-dans-des-sources`, `2b-ecrire-le-resume`, `2b-relire-le-resume`, `2c-integrer-les-retours`. Un profil fournit un fichier par rôle.
- Les workflows reçoivent `regles`, le chemin du dossier du profil, et écrivent `${regles}/2b-relire-le-texte.md` là où ils écrivent `${skill}/references/relecture-complete.md` (`workflows/texte.js:42`). Les étapes et `references/agents-des-workflows/*.md` disent `<regles>`.
- `0-suivre-cours.py` affiche `<regles>` avec le dossier du cours : l'orchestrateur le passe tel quel.
- Un test vérifie que chaque dossier de `regles/` a un fichier par rôle et un `profil.json` complet, et que chaque consigne est atteinte depuis `SKILL.md` (prolonge `test_depot.py:146-164`).

Aucun registre, aucun chargement dynamique : un chemin de dossier et un fichier JSON, lu par `texte_de_travail/profil_de_regles.py`.

## 6. Niveaux de la phase 2b

Un niveau ajoute une passe au précédent. Le niveau par défaut est 3.

| Niveau | Passes |
|---|---|
| 1. Rapide | contrôles automatiques ; relecture complète par Opus ; seconde écoute par Whisper des passages douteux (`2b-reecouter-passages.py`) ; résumé écrit puis relu. **Aucune écoute humaine prévue.** Tous les doutes et écarts non traités sont montrés |
| 2. Courant | + écoute du cours par la personne (phase 2c) |
| 3. Complet, par défaut | + vérification des doutes, des écarts et des termes absents dans des sources externes |

- **Où se lit la table.** Dans `etapes/2b-mener-la-relecture.md`, son seul domicile. `2b-enqueter-apres-relecture.md` y renvoie. Aucun module Python ne décide des passes : ce sont des agents qui les mènent. `dossier_du_cours/fiche_du_cours.py` vérifie seulement que `niveau` vaut 1, 2 ou 3. Il refuse 4 : ce niveau n'existe pas (section 7).
- **L'ordre des passes n'est pas l'ordre des niveaux.** Au niveau 3, les sources externes sont consultées pendant 2b, **avant** la seconde écoute par Whisper (un doute né d'une source est réécouté avec les autres : `references/sources-externes.md:3`) et avant l'écoute de la personne. L'ordre réel est : contrôles, relecture par Opus, sources externes, seconde écoute, résumé, pivot, écoute humaine, reprise.
- La troisième écoute avec `large-v3` reste une demande à part, en 2c (`etapes/6-trancher.md:71-74`). Ce n'est pas un niveau.

**Le niveau remplace deux réglages.** `sources_externes` devient « niveau 3 ». `ecoute_humaine` devient « niveau 2 ou 3 ». Les deux champs disparaissent de la fiche.
- **Leurs lectures, toutes relevées.** `sources_externes` : `cours/creation.py:37` (valeur d'office), `repartition/composition.py:27`, `workflows/plusieurs-cours.js:26,56-57,87`, `workflows/texte.js:11,44`, et les consignes `etapes/4-rediger.md:25`, `etapes/5-relire.md:24,36`, `etapes/6-trancher.md:49,63`, `references/integrer-les-retours.md:10,62`, `references/relecture-complete.md:18,40`, `references/plusieurs-cours/controler.md:7`, `preparer.md:21,26`. `ecoute_humaine` : aucun module ne décide d'après lui ; il est recopié par `repartition/composition.py:27` et lu par l'agent dans `etapes/6-trancher.md:13`. Partout, `niveau` prend la place.
- **La question.** Les questions 11 (sources externes) et 12 (écoute humaine) de `references/questions.md` deviennent une seule question, celle du niveau, dans `questions-de-depart.md`. Elle garde les explications de la question 12 : la même page sert à répondre aux doutes et à écouter, on peut s'arrêter et reprendre, tout écouter prend au moins la durée du cours, et sans écoute les documents disent « Pas de relecture humaine ».
- **Où va le choix de la question 12** (« répondre aux doutes seulement », ou « écouter tout le cours »). Écouter tout le cours, c'est le niveau 2 ou 3. Répondre aux doutes seulement reste possible à tout niveau, à tout moment, par la même page : ce n'est plus un réglage. Au niveau 1, rien n'est attendu de la personne.
- **Une combinaison n'existe plus** : des sources externes sans écoute du cours. Un cours réel l'a. Voir « Baisser le niveau » plus bas.
- `2-produire-texte-du-cours.js` reçoit `niveau` : donné, il est écrit dans la fiche de chaque cours par le premier agent, et l'emporte.

**Quelles sources externes.** La personne l'a demandé : le niveau 3 dit lesquelles.
- **Au moment du choix.** La question du niveau nomme, pour ce cours, les sources qui serviraient, dans l'ordre de `references/sources-externes.md:9-17` : d'abord les documents donnés pour ce cours ; puis les `sources` des réglages dont `pour` correspond, les collèges d'enseignants en premier ; puis la liste du sujet (pour la médecine et les soins : la HAS, les sociétés savantes françaises puis européennes, la base publique des médicaments, l'ANSM, l'EMA, et PubMed Central en dernier ; pour les premiers secours : les recommandations nationales, puis l'ERC et l'ILCOR ; pour le droit : Légifrance). La question 11 le demande déjà : cela reste.
- **Après, ce qui a été consulté.** Aujourd'hui, seules les sources **citées** sont notées : le champ `sources` d'un point ne contient que les sources « réellement ouvertes et utiles à ce point » (`references/formats/corrections-jsonl.md:22`). Quand rien n'est trouvé, l'agent écrit « Aucune source fiable trouvée. » dans `justification` (`references/sources-externes.md`, partie « Noter »), sans dire où il a cherché. La ligne « Sources consultées » de la fiche du PDF (`pdf/fiche.py`) affiche donc en fait les sources citées. **La liste de ce qui a été consulté sans résultat manque.**
- **Ce qui est ajouté.** L'agent qui vérifie écrit `travail/sources-consultees.json` : une ligne par source ouverte, avec son titre, son origine (document du cours, réglages, liste du sujet, approuvée par la personne), le nombre de points cherchés et le nombre de points où elle a répondu. Format dans `references/formats/sources-consultees-json.md`. Le pivot le reprend dans `verification.sources_consultees`. Le chemin d'une source des réglages n'y entre pas : seulement son titre.
- **Dans le PDF**, la fiche technique a deux lignes : « Sources consultées », toutes, avec « rien trouvé » pour celles qui n'ont rien donné ; et « Sources citées ». Pour un ancien cours, la liste manque : la fiche écrit « Sources consultées : non notées pour ce cours », et garde les sources citées.

**L'état d'un cours, niveau par niveau** (section 4.5).

| Cas | État | Ce que le document montre |
|---|---|---|
| niveau 1, aucun point ouvert | `definitif` | le bandeau « Pas de relecture humaine », comme aujourd'hui |
| niveau 1, des points ouverts | `provisoire` : « N points non traités » | un encadré Écart par point, qui finit par « Pas de décision humaine prise. ». Rien d'autre n'est attendu : le cours reste ainsi tant que la personne ne répond pas aux points |
| niveau 2 ou 3, pas encore écouté | `provisoire` : « écoute prévue, pas faite », même sans point ouvert | de même, et le bandeau « Pas de relecture humaine » |
| niveau 2 ou 3, écoute commencée | `provisoire` : « écoute partielle, N diapos sur M » | la mention d'écoute partielle, qui existe déjà |
| niveau 2 ou 3, écouté, aucun point ouvert | `definitif` | la relecture humaine, avec son nom et sa date |

- **Livrer un cours de niveau 1.** Il est fini après 2b. S'il lui reste des points, sa livraison est une livraison provisoire, et son nom le dit : c'est vrai, des points ne sont pas traités. L'orchestrateur n'utilise `--definitif` que pour les cours sans raison de « provisoire ».
- **Écouter plus tard un cours de niveau 1.** `2c-ecouter-cours.py ouvrir <cours>` marche à tout niveau : la page est la même. Quand la personne demande à écouter tout le cours, le script écrit `niveau: 2` dans la fiche. Le cours devient provisoire, « écoute prévue, pas faite », jusqu'à la fin de l'écoute. Ce qui est déjà fait n'est pas refait.
- **Monter au niveau 3 plus tard** : l'agent de 2b refait seulement la passe des sources, puis la seconde écoute des doutes qu'elle ajoute. Les points nouveaux sont ouverts.
- **Baisser le niveau** est permis, par `0-suivre-cours.py completer`. Le niveau dit ce qui reste attendu. Ce qui a été fait reste écrit dans le pivot (`verification`, `relecture_humaine`), quel que soit le niveau.

**Les 141 cours existants** reçoivent leur niveau à la migration (section 8). Compté sur (texte rédigé, `sources_externes`, `ecoute_humaine`) :

| Cours | Rédigé | Sources | Écoute | Niveau donné |
|---|---|---|---|---|
| 47 | oui | oui | oui | 3 |
| 2 | non | oui | oui | 3 |
| 91 | non | non, valeur d'office (`cours/creation.py:37`) | non | 3, le défaut : personne n'a choisi « non » |
| 1 | oui | oui | non | **1, proposé** |

Le cours seul de sa ligne a eu ses sources consultées, et la personne n'a pas demandé à l'écouter. Il n'a plus de point ouvert et il a son PDF. Au niveau 3 il redeviendrait provisoire, en attente d'une écoute que personne n'a demandée. Au niveau 1 il reste définitif, et ses sources restent écrites dans sa fiche technique. La personne peut le monter.

**`deuxieme_lecture` n'est pas un niveau : c'est un report.** `deuxieme_lecture: false` veut dire « Whisper ne doit pas tourner pour l'instant », par exemple parce qu'une autre transcription occupe la carte graphique (`references/plusieurs-cours.md:23`). La seconde écoute reste due, **à tous les niveaux** maintenant : l'agent rend « à faire », et elle se fait plus tard, avant que la personne n'écoute le cours (`references/plusieurs-cours.md:29`, `enqueter.md:17`).
- Ce réglage reste tel quel : un argument d'exécution de `2-produire-texte-du-cours.js`, à part du niveau.
- **`reecoute_a_faire`, accepté.** Aujourd'hui « à faire » n'existe que dans le résultat du workflow (`plusieurs-cours.js:32,91`) : rien ne l'écrit dans le dossier du cours. L'agent écrit donc `reecoute_a_faire: true` dans la fiche, et le retire quand elle est faite. `calculer_etat_provisoire.py` en fait une raison de « provisoire ».

## 7. Cas d'essai d'évolution

| Évolution | À créer | À toucher | Hors de sa phase |
|---|---|---|---|
| Audio enregistré soi-même, sans vidéo | rien : `1-recuperer-video.py` prend déjà un fichier, et un cours sans diapos est coupé en parties | `references/plateformes/` : un paragraphe ; peut-être renommer le script en `1-recuperer-enregistrement.py` | rien |
| Le même, avec un support séparé | rien : `1-analyser-support.py` et `horodatages.json` existent | à essayer une fois de bout en bout | rien |
| Autre plateforme (Teams, Zoom, Kaltura) | `scripts/phase1/recuperation/lire_page_<plateforme>.py` si la page demande une lecture propre ; `references/plateformes/<plateforme>.md` | `1-recuperer-video.py` (aiguillage), `etapes/1-recuperer-les-sources.md` | rien |
| Export Word ou EPUB | `scripts/3-exporter-word.py`, `scripts/phase3/word/composer_document_word.py`, un test | une ligne de la table des types dans `phase3/dossier/nommer_fichiers_export.py`, `references/formats/dossier-d-export.md`, `etapes/3-exporter-le-cours.md`, `references/questions-des-exports.md`, `references/agents-des-workflows/3-exporter-un-cours.md`, `references/formats/exports-json.md`, `phase3/pdf/etapes_du_skill.py` (la notice liste les scripts), une ligne du sommaire de `SKILL.md` | **rien** : ni `fiche.json`, ni le pivot, ni un fichier des phases 0, 1 et 2. Gardé par le point 4 du test « frontière » |
| Export Anki | rien ici : le générateur de cartes lit le dossier d'export | — | rien |
| Un autre site | rien : il lit le dossier d'export | s'il lui manque une donnée, c'est une évolution du pivot, pas un export : `phase2b/pivot/`, `pivot-json.md` | — |
| Un autre PDF | `assets/3-pdf/<modèle>.css` | `3-exporter-pdf.py` (option `--modele`), `phase3/pdf/composer_document_html.py`, `exports-json.md` si le modèle se choisit au départ | rien |
| Nouveau profil (conférence, webinaire, vidéo PSE) | `regles/<profil>/` : un fichier par rôle, `profil.json` | `questions-de-depart.md` (question du profil) | aucun script |
| Nouveau périmètre (PSE, conférences) | rien dans le skill | une règle d'`emplacements` dans les réglages de la personne, avec `perimetre` et `arborescence` | aucun fichier du skill |
| Nouveau niveau de 2b | la consigne de la passe, dans chaque profil | `etapes/2b-mener-la-relecture.md`, `2b-enqueter-apres-relecture.md`, `questions-de-depart.md` | rien |
| Niveau 4, « compléter par les sources » : lire tout le cours et chercher ce que les sources y ajoutent. **Plus tard, pas construit** | une passe de 2b et sa consigne dans chaque profil ; un fichier de travail par lot ; `phase3/pdf/` et `phase3/markdown/` : un encadré « Complément » à la diapo, distinct de ce qu'a dit l'intervenant | la table des niveaux et la question du niveau ; `fiche_du_cours.py` accepte 4 ; `assembler_pivot.py` et `pivot-json.md` : une table `complements` par diapo, champ ajouté ; `reperes` ; une règle dans `document.css` | le site et le générateur de cartes, pour afficher le nouvel encadré ; rien en phases 1, 2a et 2c. Ce n'est pas « rien » : un niveau qui ajoute du contenu touche le pivot et chaque export |

Les recettes de `conception/recettes/` sont récrites sur ces lignes (dernier lot) : `ajouter-une-source.md` (remplace `ajouter-une-plateforme.md`), `ajouter-un-export.md`, `ajouter-un-profil.md`, `ajouter-un-niveau.md`.

## 8. Migration des cours existants

Relevé dans `transcription-cours-video-working-directory`, sur les clés JSON, les noms et les tailles de fichiers seulement : 141 dossiers de cours, tous avec un audio `.m4a` et un `lien` de page Panopto ; 138 avec une vidéo ; 48 avec un texte rédigé ; 50 avec `fiche-technique.json` ; 3 avec un PDF ; 2 avec une relecture humaine ; 4 avec l'ancien champ `intervenant`. Le registre a 143 entrées.

**Décidé : les 141 cours passent au nouveau rangement, en une fois.** Le code ne lit ensuite qu'un rangement.

**Ce que la migration permet de retirer du plan.**
- la double lecture de `chemins_du_cours.py` (`sources/` ou `travail/`, `fiche.json` ou `travail/infos.json`) ;
- la lecture de secours de `exports_voulus.py` (`pdf` et `livres` de l'ancienne fiche) ;
- la règle « un cours sans `niveau` » : chaque cours reçoit le sien ;
- les tests d'un cours à l'ancien rangement, remplacés par les tests de la migration ;
- l'ancien champ `intervenant` en texte : la migration l'écrit en liste, avec la fonction qui le lit aujourd'hui (`cours/personnes.py:8-18`), et cette lecture est retirée.

Restent, parce que ce sont des contenus et non un rangement : l'encadré « À retenir » dans les textes (`pdf/reperes.py:35`, repris dans `profil.json`), et les cours sans `version_outil`.

**Le dépôt de travail n'est pas sous git** : ni retour arrière, ni diff. La migration apporte donc ses propres protections.

**L'outil.** `0-migrer-cours.py`, qui appelle `dossier_du_cours/migrer_ancien_rangement.py`. Cinq commandes : `simuler` (par défaut), `appliquer`, `verifier`, `annuler`, `nettoyer-anciens-produits`. Il reste dans le skill tant qu'un ancien dossier peut exister ; une décision datée le retirera.

**Ce qu'elle fait pour un cours.** Le dossier du cours ne bouge pas : seuls des fichiers bougent dedans, par renommage, sur le même disque.

| Aujourd'hui | Ensuite |
|---|---|
| `travail/infos.json` | `fiche.json` (plus `perimetre`, `niveau`, `profil` ; `intervenant` mis en liste ; sans `pdf`, `livres`, `sources_externes`, `ecoute_humaine`) et `exports.json` (`pdf`, `livraisons`) |
| `travail/audio.*`, `video*.*`, `ressource.md`, `diapos.json`, `horodatages.json`, `captures/`, `pages/`, `planche-N.png`, `support-N.png` | `sources/`, mêmes noms |
| dans `diapos.json`, les chemins `travail/captures/…` et `travail/pages/…` du champ `support` (`diapos/support/remplacement.py:28-29`) | récrits en `sources/…` |
| `travail/transcription.json`, `segments.jsonl`, `lots/`, `ecoute.json`, `retours.md` | restent dans `travail/` |
| `texte-redige.md`, `resume.md`, `corrections.md`, `fiche-technique.json`, `document.pdf`, à la racine | laissés en place par `appliquer`. La commande `nettoyer-anciens-produits` les déplace dans la sauvegarde, plus tard, quand le site est publié |
| `transcription-brute.md` | reste à la racine |
| tout autre fichier | laissé en place et listé dans le rapport : la migration ne devine pas |

**Le niveau donné à chaque cours** (section 6), premier cas qui convient. `ecoute_humaine` ou `sources_externes` absent vaut `false`.

| Cours | Niveau |
|---|---|
| a déjà un `niveau` (créé depuis le lot G) | le sien |
| pas rédigé : aucun `NN.redige.md` | 3, le défaut |
| rédigé, écoute prévue, avec sources externes | 3 |
| rédigé, écoute prévue, sans sources externes (aucun des 141) | 2 |
| rédigé, écoute pas prévue, avec ou sans sources | 1 |

`travail/sources-consultees.json` n'existe pour aucun ancien cours : la migration ne l'invente pas, et le PDF écrit « non notées pour ce cours ».

Des fichiers de `travail/` ne sont écrits sous ce nom par aucun script du skill (cherché par `grep`) : `mots.txt`, `relecture-opus-*.md`, `diapos-mecanique.json`, `sauvegarde-horodatages/`, `sauvegarde-relecture/`, `transcription.echec`. Ils restent dans `travail/`. Le lot dit ce qu'ils sont avant de les classer.

**Les entrées d'origine des anciens cours** (section 4.6) : ce qui est perdu, ce qui se retrouve.

| Entrée | État dans les 141 dossiers | Ce que fait la migration |
|---|---|---|
| audio | présent partout | renommé, jamais copié |
| vidéo | présente pour 138 ; absente pour 3 | renommée. Absente : notée ; elle ne se retrouve qu'en la récupérant de nouveau, l'adresse de la page est connue |
| support de l'intervenant | pas dans le dossier du cours. 133 cours ont un support, connu par son nom dans `diapos.json`. Un fichier de ce nom existe à côté du cours pour les 133 | un lien physique dans `sources/support/`, si un seul fichier porte ce nom dans le dossier parent. Sinon listé, sans deviner |
| autres documents donnés | pas gardés. Leur nom est dans les titres de `ressource.md` (`recuperation/documents.py:50`) | cherchés de la même façon. Combien se retrouvent : non compté |
| sous-titres d'origine | aucun cours n'a été fait depuis des sous-titres | rien |
| captures et pages en image | présentes pour 140 cours | renommées |

**Protections.**
1. **Simulation.** Sans `appliquer`, la commande n'écrit rien. Elle affiche, cours par cours : les renommages, les JSON récrits, le niveau et le périmètre donnés, les supports retrouvés, les fichiers inconnus, les conflits (une cible qui existe déjà). Elle finit par les totaux.
2. **Refus de départ.** Elle refuse si une transcription tourne (`transcription/tour.py`), si une page d'écoute est servie, ou si des retours d'écoute ne sont pas reportés.
3. **Sauvegarde des petits fichiers.** Avant la première écriture, tous les `.json`, `.jsonl` et `.md` de chaque cours sont copiés dans un dossier daté, hors des dossiers de cours, avec leur chemin. L'audio, la vidéo et les images n'y vont pas : ils sont seulement renommés, jamais récrits.
4. **Journal par cours.** `<cours>/migration.json` liste les opérations prévues, écrit avant la première. Chaque renommage est fait d'un coup (`os.replace`). `fiche.json` est écrit en dernier.
5. **Reprise après une coupure.** Relancer `appliquer` relit le journal et fait ce qui manque. Un cours dont le journal n'est pas fini est refusé par tous les autres scripts, avec ce message.
6. **Vérification après**, par `verifier` : même nombre de fichiers et même taille totale qu'avant ; audio de même taille et de même date ; chaque chemin de `diapos.json` existe ; chaque clé de l'ancienne fiche est dans `fiche.json` ou `exports.json`, ou dans la liste des clés remplacées ; `0-suivre-cours.py` liste 141 cours dans le même état qu'avant (liste gardée par la simulation) ; les 143 entrées du registre mènent à un dossier lisible, ou sont listées. Pour les 48 cours rédigés : le pivot s'assemble, et son texte remis bout à bout est le même que celui de l'ancien `texte-redige.md`.
7. **Retour arrière.** `annuler` relit les journaux, refait les renommages à l'envers et remet les fichiers de la sauvegarde. Rien n'est donc perdu tant que la sauvegarde existe.
8. **Essai sur des copies d'abord** : les cours témoins du lot 0, puis cinq vrais cours, vérifiés, puis le reste.

**L'audio et la vidéo** ne sont ni supprimés ni copiés : un renommage dans le dossier du cours, puis un lien physique dans le dossier d'export.

**Les chemins enregistrés.**

| Où | Ce qu'il contient | Effet de la migration |
|---|---|---|
| `registre.json`, champ `dossier` | le dossier de chaque cours | aucun : le dossier ne bouge pas. `registre.py:37,55,57` lit `fiche.json` et le pivot |
| `extraits[].dossier` d'un cours recomposé | le dossier de la vidéo d'origine | aucun : ce dossier ne bouge pas. Trois cours recomposés depuis le relevé (Introduction à l'UE 2.8, BPCO, Vaccinations), essayés à l'étape 2 |
| `livres` (2 cours) | des fichiers livrés ailleurs | recopié tel quel dans `livraisons`. Les fichiers livrés ne sont pas touchés |
| réglages, `emplacements` | dossier de travail et dossier final | la personne y ajoute `perimetre`, `arborescence` et `exports` avant la migration (section 4.6). La migration donne aux 141 cours le périmètre de la seule règle qui existe. Avec plusieurs règles, elle demanderait |
| site, `chemins.local.json` | `skill` et `sources` (`chemins.exemple.json`) | `skill` est retiré par la session du site ; `sources` devient la racine des exports |

**L'ordre, pour que rien ne casse.** Le skill installé lit `main`. Le site lit l'ancien rangement et importe des modules du skill (`tools/exporter.py:75-85`).

| Étape | Quoi | Le skill installé | Le site |
|---|---|---|---|
| 1 | tous les lots, de 0 à J, sur la branche | marche : `main` n'a pas bougé | marche |
| 2 | essai sur des copies : migration, pivot, export. Cela donne des dossiers d'export d'exemple. **Fait**, voir plus bas | marche | marche |
| 3 | la session du site écrit son nouveau lecteur sur sa propre branche, avec ces exemples. Elle ne publie pas | marche | marche |
| 4 | **gel** : plus de génération, plus d'export du site. Simulation sur les 141, sauvegarde, `appliquer`, `verifier` | **ne lit plus les cours** | ne doit pas être relancé ; ce qui est en ligne reste |
| 5 | pivot et export des 48 cours rédigés, avec la branche ; PDF pour ceux qui en veulent un | de même | de même |
| 6 | le site fusionne sa branche, exporte, publie | de même | marche, sur les exports |
| 7 | fusion du skill dans `main`, mise à jour du skill installé | marche | marche |
| 8 | `nettoyer-anciens-produits` | marche | marche |

**Étape 2, faite le 25 décembre 2026**, sur des copies de 14 cours choisis pour leurs différences : 3 recomposés, 4 vidéos réparties, 3 tranchés, deux intervenants, aucun intervenant, ancien champ `intervenant`, titre très long, phrase de confidentialité, sans image.
- **Migration.** `simuler`, `appliquer` et `verifier` : aucun conflit, aucune erreur, moins de 15 secondes chacun. `annuler` : les 5 257 fichiers sont revenus identiques, dates comprises. Puis migrés de nouveau.
- **Pivot, export et PDF** de 11 cours : 3 définitifs, 8 provisoires. Contrôlés en ne lisant que le dossier d'export : fichiers et images présents, audio et paroles de même durée, un encadré par point ouvert dans le texte et dans le PDF, ni chemin de la machine ni état de l'autorisation. Les 3 vidéos entièrement remplacées par un cours recomposé ne sont pas exportées.
- **Refait le 26 décembre 2026** avec la version 0.13.0 (pivot au format 2) : les mêmes 11 cours, sans erreur au contrôle. 10 ont « Cours pour les cartes » ; l'essai sans image n'a pas de support. « Méningites et encéphalites » y a zéro page sûre : son support n'est pas celui de la vidéo.
- **Pas couvert** : aucun de ces cours n'a de point « maintenu », ni de source avec `apport`, ni de support autre qu'un PDF.

**À régler avant l'étape 4.**
1. **Le relevé a changé** : 146 entrées au registre, et des cours s'ajoutent. L'outil refuse de partir tant qu'une transcription ou la page d'écoute tourne.
2. **Trois cours du registre sont dans le dossier de travail du générateur de cartes** (`sources/ifsi/s3/UE 2.5 Processus infectieux/Panopto/`) : récupérés, jamais transcrits. « Pneumopathie » et « Infections urinaires et infections ostéo-articulaires » sont les mêmes vidéos que deux cours du dossier de travail ; « Processus infectieux, fièvre et septicémie » est l'enregistrement de 2025, le dossier de travail a celui de 2026. **Décidé : ne pas les migrer, et les retirer du registre**, fichiers laissés en place. À faire à l'étape 4, juste avant `simuler`, après une copie de `registre.json` : sans cours nommés, `appliquer` les prendrait, et restés au registre sans être migrés, ils arrêteraient `0-suivre-cours.py lister` dès qu'une liste en contient un.
   Règle de la personne : d'un cours enregistré plusieurs années, prendre l'enregistrement le plus récent. Si deux versions sont gardées, l'année va dans le nom du dossier : l'export le fait depuis la version 0.13.0. Aucun cours à migrer n'est dans ce cas. Un cours recomposé et sa vidéo d'origine ne sont pas deux versions.
3. **Un support ne se retrouve pas**, celui de « IEC, ARA II, diurétiques » : noté sous le nom d'origine du professeur, posé à côté sous le nom `Support - IEC, ARA II, diurétiques.pdf`. La personne l'a désigné, et c'est le même document : 48 pages, dont la 47 est la dernière utilisée, et 49 titres de diapo sur 53 retrouvés à leur page. Après la migration, en mettre un lien dans `sources/support/`, **sous le nom que citent les diapos** (`7 IEC-ARAII-Diuretique-LLEGRAND2020.pdf`), puis refaire le pivot et l'export. Essayé sur la copie : le support et « Cours pour les cartes » sont exportés, 53 pages sûres sur 53. Sans cela, le site le perdrait, et ce cours n'aurait pas de fichier pour les cartes. C'est le seul des 46 cours en ligne dans ce cas.
4. **« Particularités des infections chez les enfants »** porte `repartie_dans`, mais n'a cédé que ses 31 dernières secondes : à exporter à l'étape 5, contrairement aux trois autres vidéos réparties.
5. **Réglages** : ajouter `perimetre`, `arborescence` (clés `dossier` et `fichier`, voir `references/formats/reglages-json.md`) et `exports` à la règle d'`emplacements`. Racine choisie par la personne : le dossier `transcription-cours-video-output`, à côté du dossier de travail. Avec les noms de la version 0.13.0, le script coupe le titre dans le nom du dossier pour rester sous 259 caractères, la limite des programmes qui ne passent pas les chemins longs ; vérifié sur les 11 cours d'essai, 258 au plus. Dans le dossier de travail lui-même, deux cours la dépassaient.
6. **Temps des PDF** : 15 secondes par cours sur une machine libre, jusqu'à 2 minutes quand une transcription tourne.

`correspondance.json` (ancien dossier, `id`, dossier d'export) se fait depuis `registre.json` et le champ `dossier` de chaque `exports.json` : à refaire à la fin de l'étape 5, pour le site.

Les étapes 4 à 7 se font d'une traite. Pendant ce temps, seule la personne est gênée : elle ne lance ni génération ni export du site. Les lecteurs du site ne voient rien. En cas de problème à l'étape 4 ou 5 : `annuler`, et tout marche comme avant.

**Le premier export de presque tous les cours sera provisoire.** Compté sur les 48 cours rédigés :

| | Cours |
|---|---|
| au moins un doute ou un écart sans décision, écoute voulue, pas écouté, sans PDF | 45 |
| aucun point ouvert, écouté, avec PDF | 2 |
| aucun point ouvert, écoute non voulue, avec PDF | 1 |
| relecture par Opus notée (`relecture_modele`) | 48 : aucun cours n'est refusé |
| **définitifs** (sections 4.5 et 6) | **3**, si l'écoute des 2 cours écoutés est complète |
| **provisoires** | **45** |

Ce que cela implique :
- **45 PDF nouveaux, tous provisoires.** Les 48 cours veulent un PDF (`pdf` vrai), et seuls 3 en ont un. Le premier export en fabrique 45, avec un encadré Écart « Pas de décision humaine prise. » par point ouvert. Le site peut les publier. Les 4 cours à phrase de confidentialité sont traités comme les autres.
- **Pour le site, qui publie déjà ces cours.** Il les montre aujourd'hui avec leurs points douteux, sans mot « provisoire ». Rien ne doit être dépublié. La mention doit être courte et dire la raison (« 4 points à vérifier, pas encore écouté »), pas alarmer. Le prompt du site le demande (section 10).
- **`--definitif`** refuse ces 45 cours tant que la personne n'a pas tranché et écouté. La livraison finale ne change donc pas pour eux : elle attend, comme aujourd'hui.
- **Pour la personne.** Le compte « définitif » ne montera qu'avec les écoutes. `0-suivre-cours.py` affiche déjà ce qui attend ; il affichera l'état du pivot.

## 9. Lots

**Organisation.** Une branche (`refactor-trois-phases`), un commit par lot, une seule fusion à la fin. Les lots se suivent : presque tous touchent `tests/test_depot.py`. Un sous-agent Opus neuf par lot. Il reçoit ce plan, les sections 3 et 4, son lot. Il relève les numéros de ligne, ne lance que les tests touchés, ne commite pas, et rend les fichiers changés, les écarts au plan et ce qu'il n'a pas vérifié. L'orchestrateur lit le diff, lance tous les tests puis le témoin, et commite.

**Les noms dans les lots.** Jusqu'au lot I, les fichiers existants gardent leur nom actuel. Un fichier **créé** par un lot prend tout de suite son nom et son paquet définitifs (section 3.3).

**Témoin.** `tests/temoin.py` (lot 0), trois commandes : `--figer <cours…> <référence>`, `<cours…> <sortie>`, `--comparer <référence> <sortie>`. Pour chaque cours, il écrit dans un dossier hors du dépôt : les quatre Markdown assemblés, `fiche-technique.json`, le HTML du PDF (`pdf/document.py:composer`, date du jour neutralisée), et le JSON de la page d'écoute (`ecoute/donnees.py:donnees`). Cours témoins, copiés hors des dépôts : un cours avec support et PDF, un sans image, un avec relecture humaine, un avec des points ouverts, un cours recomposé s'il en existe un. Ce sont des contenus de tiers : la référence n'entre dans aucun dépôt. Le cours d'essai de `tests/banc.py` sert de cinquième témoin, lui versionnable.

| Lot | Contenu | Preuve | Risque |
|---|---|---|---|
| 0 | `tests/temoin.py`, référence figée ; mesure de départ des workflows | 121 tests réussis ; témoin égal à lui-même deux fois de suite ; tokens et durée notés | une sortie qui change d'un lancement à l'autre (dates) |
| A | Tests « frontière » et « convention », avec leurs exceptions | tests réussis ; chaque exception nomme son lot | exceptions trop larges : une par ligne du constat, pas par fichier |
| B | Liens croisés défaits, paquets partagés créés | témoin identique | import en boucle entre paquets partagés et domaines |
| C | Règles sorties du moteur, profil `cours-ifsi` ; `travailler-sans-workflow.md` | témoin identique ; essai d'un vrai lot | une consigne plus introuvable par un agent |
| D | Le pivot, écrit par l'assemblage | pivot des témoins conforme au format ; test « pivot public » | une donnée oubliée, vue seulement au lot E |
| E | Les exports lisent le pivot ; `exports.json` ; noms et types du dossier d'export ; entrées du cours ; champ `apport` des sources ; reprise coupée | HTML du PDF et Markdown identiques, aux écarts listés près ; tests des noms et des longueurs | le PDF change sans qu'on le voie ; un fichier de la personne retiré par erreur |
| F | Provisoire et définitif ; un seul encadré « Écart », avant et après la décision ; « (provisoire) » dans les noms | tests des états ; autant d'encadrés « Pas de décision humaine prise. » que de points ouverts ; témoin définitif inchangé, aux lignes de légende près | un export provisoire pris pour définitif |
| G | Niveaux de 2b, sources consultées, report de la seconde écoute ; un cours seul par workflow | tests des workflows aux trois niveaux ; mesure refaite | une passe oubliée à un niveau ; une consigne d'agent trop longue |
| H | Contrat 1→2 ; fichiers d'origine gardés ; périmètre ; outil de migration ; `1-titrer-diapos.js` | témoins migrés, sorties identiques ; tests de la migration (simulation, coupure, retour arrière) ; essai réel sur une vidéo | une migration qui perd un fichier ; la répartition, qui écrit des sources |
| I | Rangement et renommage | témoin identique, aux noms de scripts près ; `git grep` des anciens noms vide | le site et le skill installé, qui lisent `main` |
| J | Clôture | tous les tests ; documentation régénérée | — |

### Lot 0 — Préparer
Écrire `tests/temoin.py`. Figer la référence sur les cours témoins. Noter le nombre de tests.

**Mesure de départ des workflows.** Les deux voies existent déjà : elle se fait donc avant tout changement.
- **Qui.** La personne ouvre une session de génération. C'est l'agent principal qui lance : un sous-agent n'a pas l'outil Workflow.
- **Sur quoi.** Deux copies du même cours témoin, hors des dépôts, transcrit, diapos titrées, pas encore découpé. Skill installé depuis `main`.
- **Copie A**, la voie d'aujourd'hui pour un cours seul : étapes 4 et 5, avec `texte.js`, `resume.js`, et le reste fait par l'agent principal. **Copie B** : `plusieurs-cours.js` avec ce seul cours.
- **À noter pour chacune** : tokens et durée (ceux que la session et le workflow affichent), nombre de corrections, de doutes et d'écarts, sortie de `controler`. Le tout dans `conception/decisions/<date>-un-cours-par-workflow.md`.
- **Si B est moins bon** (plus de tokens et plus long, ou un texte moins sûr) : le dire à la personne avant le lot G. Le lot G ne fait alors que les niveaux ; les étapes gardent leur voie d'aujourd'hui pour un cours seul. Le fichier de repli et le workflow des diapos ne dépendent pas de cette mesure.

### Lot A — Les deux tests
Écrire les tests de la section 3.1 et de la section 3.4, d'après une table « module actuel → phase » : `recuperation`, `diapos` en 1 ; `transcription`, `repartition`, `redaction/lots.py` en 2a ; `redaction/controles`, `redaction/assemblage.py`, `transcription/relecture.py` en 2b ; `ecoute`, `redaction/decisions.py` en 2c ; `pdf`, `livraison` en 3. Chaque ligne des tableaux 2.2 et 2.3 devient une exception, avec son lot. Les points « deux mots » et « aucun doublon » du test de convention reçoivent la liste des noms actuels comme exceptions du lot I. Aucun fichier du skill ne change.

**Fait. Ce que les tests ont montré, à reprendre dans les lots suivants** (`tests/test_frontieres.py` range chaque exception sous son lot) :
- **B** : `mise_en_forme/markdown_en_html.py` ne peut pas importer `pdf/reperes.py`. Les repères lui sont donnés en argument dès ce lot, pas au lot C. Deux messages d'erreur de plus citent un script : `cours/dossier.py:27` et `diapos/support/remplacement.py:47`.
- **E** : `cours/fiche_technique.py` est aussi importé par `cours/creation.py` et `repartition/composition.py` ; `redaction/assemblage.py` importe `redaction/tableau.py`, de la phase 3 ; `8-livrer-fichiers.py` importe `livraison/nettoyage.py`, de la phase 1. `pdf/document.py` et `livraison/copie.py` importent `cours/verrous.py`, qui ne part qu'au lot F : entre les deux, le script d'entrée fait ces refus.
- **H** : `cours/dossier.py` importe `cours/lots.py` et `cours/parties.py` : `dossier_du_cours` dépendrait de `texte_de_travail`. À défaire en récrivant ce fichier.
- **I** : couper `relire` de `3-transcrire-audio.py`. Dans `test_depot.py`, les motifs `[0-9]-*.py` et `\d-` ne verraient pas les scripts `2a-`, `2b-`, `2c-` : les changer avant de renommer.
- Les tests ne voient ni les attributs lus (`cours.lots`), ni les fichiers Markdown relus par la phase 3 : `bilans.py:14-25`, `notice.py:19`, `document.py:28`, `contenu.py:13-15`, `registre.py:14,54`, `flux.py:107`, et les segments écrits par `sous_titres.py`. À vérifier à la main dans leur lot.

### Lot B — Défaire les liens croisés
Créer `sources_du_cours/`, `texte_de_travail/`, `mise_en_forme/`, et y déplacer sans récrire :
- `redaction/marques.py` et `ENCADRE_DOUTE` vers `texte_de_travail/marques_du_texte.py` ;
- `ecoute/blocs.py` et `blocs_par_diapo` vers `texte_de_travail/blocs_modifiables.py` ;
- `audio_du_cours` vers `sources_du_cours/trouver_audio.py`, dont `transcription/audio.py:13` se sert ; `nom_image` vers `sources_du_cours/nom_image_diapo.py` ;
- `recuperation/recadrage.py` vers `sources_du_cours/recadrer_horodatages.py`, `diapos/planches.py` vers `sources_du_cours/planches_de_controle.py` ;
- `en_secondes` vers `socle/temps.py` ;
- `pdf/contenu.py` vers `mise_en_forme/markdown_en_html.py`, `redaction/entete.py` vers `mise_en_forme/entete_des_fichiers.py`, et avec eux `cours/personnes.py`, `cours/extraits.py`, `cours/relecture.py`.

Retirer les noms de scripts des messages d'erreur (section 2.4). Suivre : `tests/banc.py:23`, les tests de chaque paquet, `docs/generer.py:36`.
Preuve : témoin identique ; exceptions du lot retirées.

### Lot C — Les règles hors du moteur
- `git mv` des consignes vers `regles/cours-ifsi/` (section 3.3). Couper `references/formats/corrections-jsonl.md`. Écrire `references/formats/texte-de-travail.md` avec ce que les consignes de rédaction disent du format, sans le recopier des deux côtés.
- Sortir d'`etapes/5-relire.md` et d'`etapes/6-trancher.md` ce qui est donné aux sous-agents comme règle ; l'étape y renvoie.
- Écrire `profil.json` et `texte_de_travail/profil_de_regles.py`. Remplacer `pdf/reperes.py`, les `LEGENDE_*` de `redaction/assemblage.py:11-21`, `DIT_PAR_NATURE` et les seuils de `controles/oral.py`, `longueurs.py`, `ensemble.py:34`. `mise_en_forme/markdown_en_html.py` reçoit les repères en argument (`pdf/contenu.py:7` les importe aujourd'hui).
- Workflows : argument `regles` (`texte.js:31,42`, `resume.js:38,40`, `repartition.js:33`, `plusieurs-cours.js:41`, `reprise.js:36`). Suivre `tests/test_workflows.py`.
- La légende 🗣 de `assets/ecoute/ecoute.html:61` et les réponses de `point.js:9-14` restent : elles parlent du format commun et de la mécanique des points, pas d'un profil. Les classes CSS par encadré restent : elles suivent `genre`, qui est une clé du moteur. Le dire dans la liste des exceptions restantes.

- **`references/travailler-sans-workflow.md`** (section 3.5) : y déplacer `etapes/4-rediger.md:35-47`, `etapes/5-relire.md:22-28,62-71`, `references/repartir-les-cours.md:20`, et la phrase de repli de `references/plusieurs-cours.md:3` et de `references/ecouter-sans-claude.md:33`. Chaque étape garde une ligne de renvoi. `references/reecrire-un-cours.md:9` y renvoie pour ses sous-agents. Test : chaque fichier de `workflows/` y est cité. À ce lot, il décrit les cinq workflows existants. Le lot G y ajoute la voie à la main de 5a, 5b, 5c, 6b et 6c, et la règle du cours entamé à la main. Le lot H y ajoute la section de `1-titrer-diapos.js`.

Preuve : témoin identique. Les prompts des agents ne diffèrent que par les chemins (comparer la sortie de `tests/test_workflows.py`). Essai avec de vrais agents : un lot d'un cours témoin, rédigé puis relu avec la branche comme `<skill>` ; réussi si les deux agents trouvent et suivent leurs consignes.

**Faits (lots 0, B et C), et ce que la suite doit savoir :**
- **Lot 0** : la mesure de départ des workflows n'est pas faite. Elle est due avant le lot G. Aucun vrai cours n'est recomposé ni sans image : le témoin a une copie dont les images ont été retirées, et la répartition n'est couverte que par les tests.
- **Lot C** : `pdf/document.py` importe `texte_de_travail/profil_de_regles.py`, exception à retirer au lot E, quand le pivot donnera les repères. Les encadrés Doute et Écart sont décrits dans `references/formats/texte-de-travail.md`, et non plus dans la règle de mise en valeur : la section 4.5 et le lot F s'y appliquent.
- **Essai réel du lot C** (un lot de 11 diapos, Sonnet puis Opus). Au premier essai, le rédacteur a sauté `2a-rediger-4-se-relire.md`, désigné par « les quatre `2a-rediger-*.md` ». Chaque fichier à lire est maintenant nommé, et le second essai les a tous lus. Règle pour la suite : une consigne d'agent nomme ses fichiers, jamais par un motif.
- **Règles à éclaircir, déjà floues avant ce refactor** (signalées par le relecteur, non changées ici) : un chiffre dit autrement que sur la diapo est-il un `ecart` ou un `doute` ? 🗣 devant **À savoir** quand la diapo montre le fait : l'exception n'est écrite que dans `controles/oral.py`.

### Lot D — Le pivot
- Créer `pivot_du_cours/lire_pivot.py` (lire, numéro de format, refus d'un format inconnu) et `references/formats/pivot-json.md`.
- Créer `phase2b/pivot/` : `assembler_pivot.py` écrit `pivot.json` en plus des fichiers actuels ; `choisir_champs_publics.py` reprend `cours/fiche_technique.py` ; `calculer_etat_provisoire.py` calcule l'état, encore sans effet. `redaction/assemblage.py` les appelle.
- `fiche-technique.json` est encore écrit, pour la comparaison.

Preuve : pour chaque témoin, les clés de `fiche-technique.json` sont dans le pivot avec la même valeur ; le texte du pivot, remis bout à bout, redonne `texte-redige.md` sans son en-tête ; test du format ; test « pivot public » (ni `accord`, ni `exports`, ni chemin absolu, ni `.m3u8`).

**Fait. Ce que la suite doit savoir :**
- Le format réel est dans `references/formats/pivot-json.md`, qui l'emporte sur l'exemple de la section 4.4. En plus de cet exemple : `explications` (légendes et notice), `support.pris`, `reperes[].ancien`. `fichiers.logo` s'appelle `image_de_l_organisme`, parce que le test « pivot public » refuse la clé `logo`.
- `perimetre` et `arborescence` arrivent au lot E, `niveau` et `sources_consultees` au lot G, les fichiers d'origine au lot H. Ce sont des ajouts : `format` reste à 1.
- Une source dont le lien n'est pas une adresse web perd ce lien dans le pivot : une source des réglages peut être un fichier de la machine.
- `completer` ne refait pas le pivot : après une information corrigée, il faut relancer l'assemblage. Le lot E le fait dire par le script.

### Lot E — Les exports lisent le pivot
- `pdf/document.py`, `bilans.py`, `fiche.py`, `garde.py`, `notice.py`, `pied.py` prennent le pivot au lieu de `Cours`. `document.py:57-63` (contrôle et assemblage) est retiré : `7-creer-pdf.py` dit de lancer l'assemblage si le pivot manque.
- `phase3/markdown/` : les quatre Markdown sont écrits depuis le pivot, dans le dossier d'export : « Cours complet rédigé » (sans tableau), « Résumé du cours », « Corrections et doutes » (le `corrections.md` d'aujourd'hui), et la transcription brute. Champ `apport` dans `sources` : `references/formats/corrections-jsonl.md`, consigne de vérification dans les sources, consigne d'intégration des décisions (encadré Écart). Le pivot le porte dans les `sources` de chaque point.
- **Noms** : `livraison/nom.py` devient `phase3/dossier/nommer_fichiers_export.py`, avec la table des types et les cinq règles de longueur (section 4.6) : limites du dossier d'export, question du nom court, coupe pour une livraison ailleurs. Le PDF passe toujours par `produire`. `dossier_du_cours/arborescence_du_cours.py` lit `perimetre` et la règle d'`emplacements`. Jusqu'au lot H, un cours sans `perimetre` prend celui de la règle. `references/formats/dossier-d-export.md` et `reglages-json.md`.
- **Entrées du cours** : `phase3/dossier/lier_entrees_du_cours.py` met dans le dossier d'export les fichiers que le pivot désigne, par lien physique ou copie. Le pivot liste ce qui existe ; les fichiers d'origine n'arrivent qu'au lot H.
- **Un nom qui change** : la phase 3 retire les fichiers de l'ancienne liste `fichiers`, et seulement eux.
- **`exports.json`** : créer `dossier_du_cours/exports_voulus.py` et `references/formats/exports-json.md`. `cours/creation.py` recopie la clé `exports` des réponses. `7-creer-pdf.py:29` et `livraison/copie.py:19,47-55` ne lisent plus `travail/infos.json` : le script d'entrée leur donne les exports voulus. Couper `references/questions.md`.
- `3-exporter-dossier.py` remplace `8-livrer-fichiers.py`. Les livraisons sont notées dans `exports.json`.
- **Reprise coupée** : `workflows/reprise.js` perd `pdf` (lignes 27, 53-55) et la phase « Produire », qui devient `workflows/3-exporter-cours.js`. `references/plusieurs-cours/controler.md:14` ne rend plus `pdf`. `produire.md` lit les exports voulus. `etapes/6-trancher.md` dit à l'orchestrateur d'enchaîner les deux workflows. Suivre `tests/test_workflows.py`.
- `cours/registre.py:14,54` : un cours est fait quand son pivot existe. Le registre ne regarde plus `document.pdf`.
- `fiche-technique.json` et les Markdown de la racine ne sont plus écrits. `ecoute/report.py:21-24` compare au pivot.

Preuve : HTML du PDF identique ; Markdown identiques ; test « frontière » sans exception pour la phase 3, points 2 et 4 compris ; point 7 du test de convention. Tests des noms : champ absent, plusieurs supports, nom entier quand le chemin dépasse 259 dans le dossier d'export, refus si dossier + 13 dépasse 259 ou si le nom dépasse 255, volume sans nom court (la limite de 259 s'applique), coupe puis refus dans une livraison ailleurs, deux cours de même nom livrés au même endroit, titre corrigé (l'ancien fichier part, un fichier étranger reste), disque sans lien physique. Test : dans le pivot, chaque source d'un point a un titre, et aucun `apport` ne dépasse 400 caractères ; le pivot n'a pas de clé `complements`. Test : un `.md` modifié à la main ne change pas le HTML du PDF. Écarts prévus dans le contenu : aucun pour les cours témoins, qui n'ont pas `apport`.

**Fait. Ce que la suite doit savoir :**
- Formats réels : `references/formats/dossier-d-export.md` et `exports-json.md`. Clé `racine` en plus dans `exports.json` ; `a_retirer` dans « Données du cours », pour un ancien fichier qu'un programme tenait ouvert.
- La transcription brute est copiée, pas refaite : la refaire changeait son en-tête dans 3 témoins.
- `7-creer-pdf.py` et `3-exporter-dossier.py` écrivent chacun tout le dossier d'export.
- **Lot F** : le PDF ne voyait plus une correction écrite dans la page d'écoute après l'assemblage. Les scripts d'export refusent un pivot plus ancien que le texte de travail.
- **Lot H** : retirer la lecture de secours de `pdf` et `livres` dans `infos.json` (`dossier_du_cours/exports_voulus.py`) ; ajouter `exports`, `perimetre` et `arborescence` à la règle d'`emplacements` de la personne, avec son accord : sans racine, l'export refuse.
- **Site** : il importe des modules que ce lot a déplacés ou supprimés. Il ne marchera pas avec cette branche avant d'avoir été adapté (section 10).

### Lot F — Provisoire et définitif
Section 4.5 : `calculer_etat_provisoire.py` prend effet, `--definitif`, bandeau et mentions du PDF, en-tête des Markdown, « (provisoire) » dans les noms (table de la section 4.6), encadré Écart des points ouverts dans le PDF et dans « Cours complet rédigé » (`phase3/pdf/encadres_des_points_ouverts.py`, son pendant dans `phase3/markdown/`), règles 6 et 7 de `SKILL.md`, étapes 2c et 3, argument `definitif` de `3-exporter-cours.js`. Supprimer `cours/verrous.py`. Écrire `conception/decisions/<date>-export-provisoire.md`, qui note aussi le comportement changé de la reprise.

**Un seul encadré « Écart »** (section 4.5) : chaque ligne du tableau « Tout ce qui lit ou écrit `**Doute**` », le contrôle qui compte en deux, la décision datée `<date>-un-seul-encadre-ecart.md`. Ce lot vient après le lot C : les règles sont alors dans `regles/cours-ifsi/` et `profil.json`, sous leurs nouveaux noms.

Preuve : tests des états de la section 6 (les cinq cas, plus retours pas reportés et seconde écoute à faire), du refus de `--definitif`, du remplacement d'un PDF provisoire par le définitif dans le dossier d'export et dans une livraison. Le HTML d'un PDF provisoire a autant d'encadrés « Pas de décision humaine prise. » que de points ouverts ; celui d'un définitif n'en a aucun. Tests du contrôle : un encadré « Doute maintenu » de trop ou en moins, un encadré tranché de trop ou en moins, un `**Doute**`, un « Pas de décision humaine prise. » écrit dans un lot. **Écarts prévus du témoin, voulus** : la ligne de légende des Markdown et du PDF et la ligne de la notice, où « Doute » disparaît ; le texte des règles de mise en valeur. Rien d'autre : aucun cours témoin n'a d'encadré `**Doute**`. Un PDF provisoire est imprimé et regardé une fois.

**Fait. Ce que la suite doit savoir :**
- L'encadré d'un point ouvert est fait à un seul endroit, `phase3/markdown/encadrer_points_ouverts.py` : le PDF met en page ce même Markdown.
- `cours/verrous.py` est coupé en deux : `dossier_du_cours/retours_en_attente.py` et `phase2a/lots/refuser_contenu_non_verifie.py`. `dossier_du_cours/refuser_pivot_perime.py` arrête un export si le cours a changé depuis l'assemblage.
- `reecoute_a_faire` rend déjà un cours provisoire ; le lot G l'écrit.
- Dans les anciens cours, sans `apport`, un encadré ouvert reprend toute la `justification` : 6 à 11 lignes.
- La notice du PDF déborde sur une seconde page. C'était déjà le cas avant ce lot.

### Lot G — Niveaux, et un cours seul par workflow
Section 6 : champ `niveau` à la place de `sources_externes` et d'`ecoute_humaine`, partout où la section 6 les relève ; question du niveau, qui nomme les sources ; table dans l'étape 2b ; `travail/sources-consultees.json`, écrit par l'agent qui vérifie, repris dans le pivot et dans la fiche du PDF ; `2c-ecouter-cours.py` qui monte le niveau à 2 ; `reecoute_a_faire`. `deuxieme_lecture` reste un argument à part. Jusqu'au lot H, un cours sans `niveau` prend 3. Décision datée.

Un cours seul par workflow (section 3.5, point 1), si la mesure du lot 0 ne s'y oppose pas :
- `etapes/4-rediger.md`, `5-relire.md` et `6-trancher.md` sont raccourcies. Leur procédure passe dans `enqueter.md`, `finir.md`, `integrer.md` et `controler.md`, qui ne renvoient plus aux étapes. `regles.md:9` passe dans `produire.md`, seule consigne qui suit encore des étapes. Chaque consigne reste sous 120 lignes (`test_depot.py`) : sinon la couper par sujet.
- `references/plusieurs-cours.md` est supprimé : son contenu va dans les deux étapes. La ligne « Rédiger et relire plusieurs cours » du tableau de `SKILL.md` aussi. `references/ecouter-sans-claude.md` garde le lancement de la reprise, et l'étape 6 y renvoie dès un cours.
- `travailler-sans-workflow.md` reçoit la voie à la main et la règle du cours déjà entamé.
- Pour cela, les workflows eux-mêmes ne changent pas : ils acceptent déjà un seul cours.

Preuve : `tests/test_workflows.py` aux trois niveaux, et avec `deuxieme_lecture: false` à chacun (l'agent rend « à faire ») ; au niveau 3, le comportement est celui d'aujourd'hui avec `sources_externes` ; chaque consigne citée par un workflow existe et, sauf celle de l'export, ne cite plus `etapes/` (test). **Mesure refaite** par la personne, dans une session de génération, sur une troisième copie du cours témoin, avec la branche : tokens, durée et points comparés à la copie B du lot 0. Un écart net en plus se cherche dans les consignes allongées avant de continuer.

**Fait : les niveaux. Un cours seul par workflow attend la mesure de la personne.** Ce que la suite doit savoir :
- `dossier_du_cours/niveau_de_relecture.py` est seul à lire `niveau` : valeur d'office, valeurs permises. Il ne va pas dans `fiche_du_cours.py`, comme la section 6 le disait : `cours/dossier.py` n'est coupé qu'au lot H, et c'est un autre sujet.
- Dans `plusieurs-cours.js`, `niveau` n'est pas écrit pour un cours « déjà fini », ni pour un cours déjà relu qu'il ferait passer à 3 : aucune passe des sources ne suivrait. Ces cours montent à la main (« Changer de niveau », `etapes/5-relire.md`). `texte.js` exige `niveau`, sans valeur d'office.
- `reecoute_a_faire` s'écrit `true`, puis `false` : `completer` ne retire pas une clé.
- **Lot H** : la règle de conversion des anciens champs est en section 8. Retirer alors la valeur d'office d'un cours sans `niveau`, et `donner_niveau` dans `tests/temoin.py`. `travail/sources-consultees.json` reste dans `travail/`.

### Lot H — Contrat 1→2
- `recuperation/sous_titres.py` n'écrit plus ni segments ni fiche : il écrit `sous-titres.jsonl`, et `2a-transcrire-audio.py` les prend.
- `2-extraire-diapos.py:35` demande à `dossier_du_cours` si la rédaction a commencé.
- `cours/dossier.py` ne connaît plus que le nouveau rangement (`sources/`, `fiche.json`), et refuse un ancien dossier en disant de migrer. `tests/banc.py` crée son cours d'essai au nouveau rangement.
- **Outil de migration** (section 8) : `0-migrer-cours.py` et `dossier_du_cours/migrer_ancien_rangement.py`. Les lectures de secours posées aux lots E et G sont retirées. Les cours témoins sont migrés, et la référence du témoin est refaite.
- `perimetre` dans la fiche, demandé à la création d'après la règle d'`emplacements`.
- La phase 1 garde les fichiers d'origine : support dans `sources/support/`, autres documents dans `sources/documents/`, sous-titres dans `sources/sous-titres-origine.<ext>` (section 4.1). `1-lire-documents.py`, `1-analyser-support.py` et `recuperation/sous_titres.py` le font. Le pivot les liste.
- `references/formats/sources-du-cours.md`, `dossier-du-cours.md`.

- **`workflows/1-titrer-diapos.js`** (section 3.5, point 2), créé sous son nom définitif, avec `references/agents-des-workflows/1-titrer-les-diapos.md`. `etapes/2-extraire-diapos.md` perd les lignes 14 à 22 et y renvoie. `references/repartir-les-cours.md` dit de le relancer sur le cours recomposé quand un support attend. Section ajoutée à `travailler-sans-workflow.md` : sans l'outil, l'agent principal suit lui-même la même consigne. `SKILL.md` et `conception/architecture.md:99` le citent.

Preuve : les témoins migrés donnent les mêmes sorties qu'avant ; test d'un cours créé au nouveau rangement ; test de la répartition, qui crée un cours recomposé. Tests de la migration, sur une copie du cours d'essai mise à l'ancien rangement : la simulation n'écrit rien ; une coupure au milieu se reprend ; `annuler` rend un dossier identique octet pour octet ; un fichier inconnu reste en place ; un ancien dossier est refusé par les autres scripts. Pour le workflow : dans `tests/test_workflows.py`, un agent par vidéo, arguments incomplets refusés, schéma de retour, aucun fichier de la phase 2 dans le prompt. **Essai réel** sur une copie d'une vidéo déjà titrée, avec et sans support : titres et choix comparés à ceux du cours fait à la main ; tokens et durée notés.

**Fait, sauf la migration des vrais cours, à la demande de la personne.** Ce que la suite doit savoir :
- **Essai réel de `1-titrer-diapos.js`**, sur deux copies de cours déjà titrés, sans leurs titres et avec deux intrus chacune (un doublon, une image unie), un cours avec support et l'autre sans : 47 titres sur 47 justes, les 4 intrus retirés, 2 vrais doublons de plus retirés, les 20 pages du support bien choisies, un trou dans les diapos signalé. 188 000 tokens et 54 secondes pour les deux. `sonnet`, `medium` suffit. L'essai n'avait ni annotation de l'intervenant, ni page différente de la capture : `a_decider` n'a pas servi.
- **Essai de la migration à l'échelle**, sur une copie des 146 cours du registre où l'audio, la vidéo et les images étaient remplacés par de petits fichiers : 145 migrés et vérifiés, 1 arrêté (retours d'écoute pas reportés), puis tous annulés.
- `titrer` redessine les planches quand il retire une diapo : un agent relancé lisait sinon les anciens numéros.
- Les témoins migrés et leur nouvelle référence sont à côté des anciens, `cours-migres/` et `reference-lot-h/`.
- Pourquoi et comment : `conception/decisions/2026-12-25-rangement-et-migration-des-cours.md`. Mode d'emploi : `references/migrer-les-anciens-cours.md`.
- `cours/dossier.py` a disparu : `dossier_du_cours/{chemins_du_cours,fiche_du_cours,dossier_des_regles,avancement_du_cours}.py` et `texte_de_travail/contenu_du_cours.py`. Un test refuse un chemin de cours écrit hors de `chemins_du_cours.py`.
- Avant l'étape 4 de la section 8 : reprendre les écoutes pas reportées avec l'ancienne version du skill, et noter `perimetre` dans les réglages, ou donner `--perimetre`.
- Un pivot écrit avant la migration est à réassembler : le cours a changé après lui.
- **Lot I** : renommer `infos-json.md` en `fiche-du-cours.md`. L'outil de migration cite les noms des scripts, anciens et nouveaux, dans `travaux_en_cours.py`. `0-migrer-cours.py` garde une exception dans `test_frontieres.py`, qui part avec lui.

### Lot I — Rangement et renommage
Avant : fusionner `main` dans la branche si elle a avancé, refaire la référence du témoin.
- `git mv` selon la section 3.3, fichier par fichier. Seuls les chemins et les imports changent. `cours/` disparaît. `references/plusieurs-cours/` devient `references/agents-des-workflows/`.
- Page d'écoute : les imports entre modules JavaScript, les balises des deux pages HTML, et la table des fichiers servis (`ecoute/serveur.py:23`).
- `SKILL.md` (tableau des étapes), `etapes/`, `references/`, `workflows/` (`meta.name` et chemins `scriptPath`), `assets/`, `pdf/etapes.py` (noms des scripts dans la notice), `docs/textes.py`, `docs/generer.py`, `tests/`, `README.md`, `installer.ps1` s'il cite un script.
- Les tests « frontière » et « convention » lisent les dossiers, plus la table. Leurs exceptions de noms sont retirées.
- Quatre relecteurs en lecture seule cherchent les anciens noms : scripts, consignes lues par les agents, tests et documentation, site et dépôt de travail.

Preuve : témoin identique, aux noms de scripts de la notice près ; `git grep` de chaque ancien nom ne trouve que `conception/decisions/` et ce plan ; la page d'écoute s'ouvre et enregistre une correction (essai à la main, avec `tests/banc.py`).

**Fait.** Ce que la suite doit savoir :
- **À la fusion, le raccourci du Bureau casse** : il vise `6-ecouter-et-corriger.py`. Fermer d'abord toute page « Écoute des cours » ouverte, car l'ancienne version garde le port 47811. Puis lancer une fois `2c-ecouter-cours.py raccourci`, qui remplace le raccourci sous le même nom. `references/ecouter-sans-claude.md` le dit aussi.
- **Dans le dossier de travail de la personne**, `ifsi/s3/ecoute.py` casse aussi : il lance `6-ecouter-et-corriger.py` (ligne 12) et cherche `travail/infos.json` (ligne 25), que la migration remplace par `fiche.json`. `2c-ecouter-cours.py accueil` sert la même liste : lui demander si elle garde ce script. Le site importe neuf anciens modules dans `tools/exporter.py` : il doit lire le dossier d'export avant la fusion.
- **« Un cours seul par workflow » n'est pas fait** : il attend une mesure. `references/plusieurs-cours.md` reste donc, et les étapes gardent leurs procédures.
- Hors de la table : `phase2a/transcription/choix_du_premier_lancement.py`, partagé par `2a-transcrire-audio.py` et `2b-reecouter-passages.py` pour ne pas recopier les choix d'une reprise. `redaction/assemblage.py` est fondu dans `phase2b/pivot/assembler_pivot.py`.
- Deux étapes peuvent avoir le même numéro. Les consignes citent une étape par son fichier, et une partie par son titre. La notice du PDF garde ses rangs, de 1 à 7 ; `docs/` affiche le numéro de la phase.
- `tests/` : un fichier par paquet, ou par dossier d'une phase, 228 tests comme avant. La migration garde les deux siens, pour partir avec l'outil, et les noms des exports le leur. `test_frontieres.py` n'a plus qu'une exception, celle de la migration.
- **Lot J** : `conception/architecture.md` a ses chemins et ses couches à jour, mais n'est pas récrit avec la table 3.4. Aucune décision datée n'a été écrite pour ce lot, et la version n'a pas changé.

### Lot J — Clôture
Version 0.12.0 (`.claude-plugin/plugin.json`, `credits.json`). `conception/architecture.md` récrit avec la table 3.4. Recettes de la section 7. Décisions datées : trois phases et pivot, profils, noms du dossier d'export, migration des cours. `docs/generer.py` relancé. Ce plan marqué intégré.

**Fait.** Ce que la suite doit savoir :
- Deux décisions datées s'ajoutent, `trois-phases-et-pivot` et `profils-de-regles`. Le dossier d'export et la migration avaient déjà la leur.
- La recette `ajouter-un-export.md` dit plus que la section 7 : un export refait le dossier entier et retire ce qu'il ne repose pas, donc un second fichier long à produire doit être repris comme le PDF.
- Les deux prompts de la section 10 ont été comparés aux formats réels, et corrigés.
- **À la fusion** : la liste est au lot I (raccourci du Bureau, `ifsi/s3/ecoute.py`, site).

### Hors du dépôt

| Où | Quoi | Qui | Quand |
|---|---|---|---|
| Réglages de la personne | `perimetre`, `arborescence`, `exports` dans la règle d'`emplacements` | la personne, avec un agent de génération | avant l'étape 2 |
| Copies de cours | essai de la migration, du pivot et de l'export | l'orchestrateur | étape 2 |
| Site | lire le dossier d'export (section 10), sur sa branche | la session du site | étape 3, puis publication à l'étape 6 |
| Dépôt de travail | migration des 141 cours ; pivot, export et PDF des 48 rédigés | un agent de génération, à la demande de la personne, avec la branche comme skill | étapes 4 et 5 |
| Dépôt de travail | reprise des 13 encadrés Écart existants : gras et titre complet (section 4.5) | un agent de génération, avec accord | étape 5, avant l'export |
| Dépôt de travail | `nettoyer-anciens-produits` | un agent de génération, avec accord | étape 8 |
| Générateur de cartes | prendre le dossier d'export comme source (section 10) | sa session | quand la personne le veut |

Les étapes sont celles de la section 8. Fusion dans `main` seulement après l'accord de la personne, site publié, aucune génération en cours.

## 10. Prompts pour les autres sessions

### Pour la session du site `ifsi-psl-cours`

> Le skill `transcription-cours-video` écrit maintenant, pour chaque cours, un dossier d'export qui contient tout ce que le site publie. Adapte le site pour qu'il ne lise plus que ces dossiers. Il ne doit plus exécuter ni importer aucun fichier Python du skill, et il ne refait plus jamais un PDF.
>
> **À lire d'abord** : dans le dépôt du skill, `skills/transcription-cours-video/references/formats/dossier-d-export.md` (noms des fichiers, types, qui lit quoi), `pivot-json.md` (format des données, version, règle d'évolution) et la section 8 de `conception/plans/2026-12-25-refactor-trois-phases.md`. Les deux fichiers de format font foi : l'exemple de la section 4 du plan date d'avant le code.
>
> **Où sont les cours.** Sous une racine des exports, un dossier par cours. `sources`, dans `chemins.local.json`, désigne cette racine. Un cours se reconnaît au seul fichier de son dossier qui finit par ` - Données du cours.json`. Ne devine jamais un autre nom : ce fichier donne, dans `fichiers`, le nom de chaque fichier du dossier sous une clé stable (`pdf`, `audio`, `images`…). Les noms sont longs et lisibles, avec des accents et des espaces ; ils changent si le titre est corrigé. Un titre trop long est coupé dans le nom du dossier (« … ») : prends toujours le titre dans `cours.titre`. Dans les exemples, dont la racine est longue, certains chemins dépassent 260 caractères ; avec la vraie racine, aucun.
>
> **Ce que le site prend** : Données du cours (informations, état, texte par diapo en Markdown, points avec leurs sources, paroles horodatées, corrections), `images/`, l'audio (`fichiers.audio.nom`), le PDF (`fichiers.pdf.nom`) et le support de l'enseignant (point 13). Le reste du dossier ne le concerne pas : « Cours pour les cartes », les autres documents, les sous-titres, la vidéo. Le dossier ne contient rien de privé : ni l'état de l'autorisation, ni chemin de la machine. Il contient des œuvres d'autrui : ne publie que ce que le site publie déjà.
>
> **À faire dans `tools/exporter.py`** :
> 1. Supprimer `skill()` et la clé `skill` de `chemins.local.json`. `lister` cherche les fichiers ` - Données du cours.json`.
> 2. `lire_infos` lit `cours.*`, `transcription.*`, `redaction.*`, `outil.version`. Les intervenants et les auteurs du support y sont des listes : reprendre dans le site la mise en forme des noms.
> 3. `construire_contenu` : pour chaque diapo, `n`, `titre`, `debut`, `image`, `parties`, `points` viennent des données. Le texte est du Markdown : le site le met lui-même en HTML, avec la bibliothèque `markdown` déjà déclarée, puis `filtrer`. Un paragraphe qui s'ouvre par un mot en gras de `reperes[].mot`, avec ou sans 🗣 devant, est un encadré de classe `reperes[].genre` ; le site a ses propres icônes par `genre`. L'encadré « Écart » sert aux doutes comme aux écarts : sa dernière ligne dit l'état (ce qui est retenu, « Doute maintenu : … », ou « Pas de décision humaine prise. »). Pour un point `ouvert`, il n'est pas dans le texte : fabrique-le depuis `points`, à la diapo, avec cette dernière ligne. Garde la même couleur avant et après la décision. Reprendre trois détails du rendu actuel : une ligne vide avant une liste, « Réponse » à la ligne dans un encadré Question, chaque ligne de l'encadré Écart sur sa ligne. La marque `[⚠ à vérifier, mm:ss]`, ou `h:mm:ss` après une heure, devient le repère cliquable d'aujourd'hui. **Montre ce que disent les sources à la diapo concernée** : chaque point de `diapos[].points` a ses `sources`, avec `apport` (ce que la source dit, en une phrase), `titre`, `page` et `lien`. Affiche-les avec le point, à sa diapo, pas dans une page à part. Quand `apport` manque (anciens cours), affiche `justification`.
>    - **Parties** : leur numéro est déjà dans le titre (« 3. Cancer »), dans `parties`, dans les `##` de `texte` et dans `resume`. N'en ajoute pas.
>    - **Page du support** : `support.page` ne s'affiche que si `support.page_sure` vaut `true`. Le PDF écrit « Diapo 12, support p. 14 : Titre (18:05) ».
>    - **Diapo dont rien n'est dit** (`texte` vide, aucun point `ouvert`) : elle reste dans les données, mais le PDF ne la montre plus ; ses `parties` passent à la diapo suivante, et les numéros gardent leurs trous. Fais pareil sur la page du cours, pour que le site et le PDF montrent la même chose.
>    - **Deuxième écoute** : dans l'encadré d'un point `ouvert`, une ligne de `justification` de la forme « Relecture automatique (…) : « … » » devient « 🎧 La deuxième écoute a entendu la même chose. » si tous les mots de `entendu` s'y retrouvent à la suite et dans l'ordre, sans compter majuscules ni ponctuation ; un signe comme `<`, `%` ou un moins compte. Sinon : « 🎧 Deuxième écoute : « … » ». Une ligne d'une autre forme ne change pas. La règle exacte est dans `scripts/phase3/markdown/resumer_deuxieme_ecoute.py` : lis-la, ne l'importe pas.
> 4. `points_douteux` : `points[].etat` vaut `ouvert`, `maintenu` ou `tranché`. Garder les deux premiers.
> 5. Audio : le fichier `fichiers.audio.nom` et les temps de `diapos[].paroles` remplacent `travail/audio.*` et `segments.jsonl`. `fichiers.audio` peut être `{"absent": "raison"}`, sans `nom` : le dire dans le bilan.
> 6. **PDF** : supprimer `infos_pdf`, `transcription_pdf`, `construire_pdf` et tout appel à un navigateur. Publier le fichier `fichiers.pdf.nom` tel quel, **même provisoire**. S'il est absent, le cours n'a pas de PDF. Si `fichiers.pdf.protege` est vrai, ne pas le publier et le dire dans le bilan. Le fichier téléchargé garde son nom lisible, donc le mot « (provisoire) » quand il y est. Quand le nom change (provisoire devenu définitif, titre corrigé), retirer du site l'ancien PDF de ce cours : un cours n'a jamais deux PDF en ligne.
> 7. La mention de partage imprimée dans le PDF vient de `cours.partage`, et le site ne peut plus la remplacer. Elle s'imprime telle quelle pour tous les cours ; 4 cours y ont une phrase de confidentialité, et ils se publient comme les autres. Dis si la constante `MENTION` doit rester affichée sur la page du cours.
> 8. `etat.version` : `provisoire` ou `definitif`. **45 des 48 cours déjà en ligne seront « provisoires » au premier export**, parce qu'ils ont encore des points à vérifier ou n'ont pas été écoutés, et 45 PDF provisoires nouveaux arriveront. Ne dépublie rien. Affiche une mention courte avec `etat.raisons`, sur la page du cours et dans le bilan. L'avertissement « corrections de la page d'écoute pas encore reprises » vient de `etat.raisons`.
> 9. Adresses : garde tes adresses, faites de `id` et de la clé du type. Ne mets pas les noms longs dans une adresse.
> 10. Vidéo répartie : `cours.repartie_dans` n'est pas vide, et des cours recomposés la remplacent, en général tout à fait. Elle n'a alors pas de dossier d'export, et la règle « garder figée » de la spec 008 s'applique. Si elle en a un, c'est voulu : elle garde un cours à elle. `catalogue.json` décide (`publier`) ; dis-le dans le bilan. Les cours recomposés ont un `id` qui commence par `cours:`, des `extraits`, et pas de `lien`. Trois reprennent l'entrée de leur vidéo au catalogue, avec les mêmes `id`, `nom` et accord : `s6yyaj` (Introduction à l'UE 2.8), `7d2tat` (BPCO), `af7jqr` (Vaccinations). Leurs heures, leurs numéros de diapo et leur audio ont changé : l'audio en ligne ne va plus avec le nouveau texte. L'introduction contient 7 min 35 de la vidéo BPCO, qui est « sans audio » : demande à la personne si l'accord avec audio vaut pour ce passage. « Particularités des infections chez les enfants » (`duwxix`) est le cas du dossier voulu : seules ses 31 dernières secondes vont à Vaccinations.
> 11. `format` vaut `2`. Refuser tout autre numéro, avec un message clair.
> 12. `page_video` et `controler_adresses` restent des règles du site : il choisit quel lien il affiche. `cours.lien` est l'adresse de la page donnée par l'étudiant, jamais une adresse de flux.
> 13. **Support de l'enseignant** (`trouver_supports`, spec 011). Le site le cherchait à côté du dossier du cours, sous le nom `Support - *.pdf` : il est maintenant dans le dossier d'export. Prends `fichiers.support`. S'il est absent ou vide, prends dans `fichiers.documents` le seul PDF dont le `nom_d_origine` commence par `Support - ` : quelques cours l'ont rangé là. Un support peut aussi être un PowerPoint : garde ta règle, un seul PDF, sinon la raison. Une entrée `{"absent": "raison"}` compte comme une absence. Rien d'autre ne change : publie-le seulement si l'accord du cours couvre `support`, et garde ta limite de taille pour l'ensemble des supports.
> 14. **`catalogue.json`, champ `dossier`.** Il contient le chemin de l'ancien dossier du cours, qui ne mène plus à rien. Désigne plutôt un cours par `cours.id`, qui ne change jamais ; le dossier d'export, lui, change si le titre ou le numéro est corrigé. `correspondance.json`, à côté des exemples, donne pour chaque cours l'ancien dossier, l'`id` et le dossier d'export ; le même fichier sera refait pour tous les cours après la migration. Garde les `id` et les `nom` du catalogue : aucune adresse ne change.
> 15. **« Modifié le » et les empreintes.** `etat.assemble_le` change à chaque assemblage, même sans changement du texte : ne le mets dans aucune empreinte. Au premier passage, toutes les empreintes changent de forme : ne marque pas les 46 cours en ligne « modifiés aujourd'hui » si leur contenu est resté le même. `date_sources` d'un cours nouveau : la date de `etat.assemble_le`.
> 16. **Texte allumé pendant l'écoute : pas encore.** Ne lis pas `diapos[].blocs` pour l'instant : les heures qu'il contient ont été jugées fausses à l'écoute, et sont en train d'être refaites. Garde ce que le site fait aujourd'hui. La règle à suivre te sera donnée quand la personne aura jugé les nouvelles heures. Ce sera toujours le texte rédigé qui s'allume, jamais la transcription (`paroles`).
>
> **Glossaire** (`tools/definitions.py`, spec 009). Le générateur de cartes écrira un seul fichier pour tout le périmètre, « glossaire IFSI.json ». Le site n'exécute plus aucun code du générateur.
>
> ```
> {"format": 1, "perimetre": "IFSI", "ecrit_le": "2026-12-26",
>  "termes": [{"terme": "Ataxie", "motif": "(?i:ataxi)",
>              "definition": "Trouble de la coordination des mouvements.",
>              "sources": [{"titre": "Collège de Neurologie, …", "lien": null}]}]}
> ```
>
> - **Importe-le seulement quand la personne le demande**, par une commande à part. Jamais pendant une publication ordinaire.
> - Vérifie d'abord tout le fichier : `format`, `perimetre`, champs, aucun terme en double, motifs qui se compilent en Python. S'il est refusé, l'ancienne copie reste entière.
> - Montre combien de termes arrivent, changent et partent, avec leurs noms, et attends l'accord. Puis remplace toutes les définitions d'un coup.
> - Garde ta copie, et n'utilise qu'elle ensuite. Elle ne va pas en clair dans git.
> - Cherche toi-même les termes dans chaque cours, avec `motif` tel quel : ne le transforme pas. Garde tes règles de recherche (`emplois`, `rang`) et `termes_ecartes`. Si un terme écarté n'est plus dans le fichier, dis-le : il a pu changer de nom.
> - Supprime le champ `glossaire` des cours du catalogue, les clés `generateur` et `cartes` de `chemins.local.json`, `commun()` et tout `runpy`.
> - **Deux règles de la spec 009 changent.** Un terme n'a plus qu'une définition, la même dans tous les cours. Un terme qui venait du glossaire d'un seul cours est maintenant souligné partout où il est employé : montre à la personne combien de mots soulignés gagne chaque cours avant de publier.
> - Tant que ce fichier n'existe pas, garde le fonctionnement d'aujourd'hui. Prépare et teste l'import avec un fichier inventé.
>
> **Calendrier.** Écris d'abord ce lecteur sur une branche, avec les dossiers d'export d'exemple : `<dossier des exemples>/exports`, à lire seulement. Ce sont des œuvres d'autrui : ne les copie ni dans le dépôt ni en ligne. Ne publie pas. Quand les vrais cours auront été migrés et exportés, tu fusionneras et tu publieras. Entre les deux, ne lance pas l'export du site : il ne trouverait plus les cours à l'ancien endroit.
>
> Mettre à jour `specs/001-site-cours-promo/contracts/preparation.md` (« Seul module qui charge le skill » n'est plus vrai) et les empreintes : elles se calculent sur les fichiers du dossier d'export.
>
> Ne modifie pas le dépôt du skill. Si une donnée manque, dis laquelle : elle sera ajoutée au pivot.

### Pour la session du générateur de cartes

Deux prompts, à donner à deux sessions différentes. Le second ne dépend pas de ce dépôt : il peut partir tout de suite.

**Prompt 1 : lire l'oral des cours.** À envoyer après la fusion de `refactor-trois-phases` dans `main` et l'export des vrais cours.

> Traite R-258 : l'oral des cours vidéo devient une source des cartes, au même rang que le PDF du cours (D454). Lis d'abord `docs/retours/Retours oral des cours vidéo Panopto (R-258).md` : les décisions et les constats y sont, je ne les répète pas ici. Numérote au journal les décisions du 26 décembre 2026.
>
> Le format est maintenant codé dans le skill de transcription. Il fait foi : `skills/transcription-cours-video/references/formats/cours-pour-les-cartes.md`, dans son dépôt. N'importe et n'exécute aucun fichier de ce skill, et ne le modifie pas.
>
> **Prendre les fichiers.** Dans le dossier d'export du cours, prends le seul fichier qui finit par ` - Cours pour les cartes.md`. Copie-le tel quel sous `texte/cours_oral.md`. Il est déjà découpé en `## p. <n>` : n'écris aucun script pour le convertir. Sa deuxième ligne donne le nom d'origine du PDF de l'enseignant et son nombre de pages. Si le PDF donné pour le cours n'a pas ce nombre de pages, arrête-toi et dis-le : les pages ne correspondraient pas. Le nom, lui, peut changer. Ne lis pas « Données du cours ».
>
> **Lire.** L'agent lit les pages du PDF et l'oral de ces pages avant d'écrire une carte. Ce qui n'est dit qu'à l'oral peut devenir une carte. Un désaccord entre les deux est montré à l'étudiant au plan.
>
> **Les marques du fichier :**
> - 🗣 : la suite n'est dite qu'à l'oral. La carte ne cite pas la page du PDF pour ce fait, mais la minute.
> - « Page non sûre. » ou `## Page inconnue` : la page sert seulement à ranger le texte. Ni la page ni son image ne vont sur la carte ; cite la minute.
> - `[NON TRANCHÉ]` : le point va au rapport. Aucune des versions n'entre dans l'inventaire ni dans une carte, même sous une forme voisine. Le reste de la diapo sert normalement.
> - Encadré `**Écart** :` qui finit par « Doute maintenu : … » : l'étudiant a vu le point, qui reste incertain. Même règle que `[NON TRANCHÉ]`.
> - `**Précision de <nom>** :` : ajout de l'étudiant, pas de l'intervenant. Ne l'attribue jamais à l'enseignant.
>
> **Avant de générer**, dis à l'étudiant si la première ligne du fichier annonce une version provisoire, et combien de points sont `[NON TRANCHÉ]`. Il choisit de les trancher d'abord ou de continuer sans eux.
>
> **Pas de fichier des cartes** dans le dossier d'export : l'export du cours a dit pourquoi, demande-le à l'étudiant. Si l'enseignant n'a pas donné de PDF, le PDF transcrit (` - PDF transcrit.pdf`, ou ` - PDF transcrit (provisoire).pdf`) sert de PDF du cours. Ses pages peuvent se voir au verso d'une carte, même publiée.
>
> **Confidentialité, à régler avant le premier cours.** L'audio, la transcription et le fichier du texte de l'oral ne vont jamais dans git ni sur un site. `texte/` et `relecture/lots/` sont suivis par git aujourd'hui : exclus `texte/cours_oral*` et les copies dans les lots, et cesse de suivre celles qui contiendraient de l'oral. Regarde aussi `cours.md` d'un cours sans PDF, `extraits.md`, `lot.md`, `croisement.md` et `phase1/`, qui peuvent le citer. Les cartes et leurs notes courtes peuvent être publiées.
>
> **À ne pas faire pour l'instant** : « Tuberculose » et « Méningites et encéphalites ». Leur PDF est plus récent que leur vidéo : attendre le bon.
>
> Montre un plan à l'étudiant avant de coder. Essaie ensuite sur un seul vrai cours, jusqu'aux cartes : seule la lecture de l'oral a été essayée. Si une donnée manque dans le fichier, dis laquelle : elle sera ajoutée dans le skill de transcription.

**Prompt 2 : le glossaire IFSI.** À envoyer dès que possible : le site l'attend pour ne plus exécuter le code du générateur.

> Écris un script qui réunit les glossaires de l'IFSI dans un seul fichier JSON, « glossaire IFSI.json ». Le site des cours l'importera quand l'étudiant le demandera, et n'exécutera plus ton code. Lis d'abord R-285 (un glossaire par périmètre), qui touche les mêmes fichiers : dis à l'étudiant s'il vaut mieux le traiter avant, ou dans le même travail.
>
> **Ce qu'il réunit** : le glossaire commun (`regles/scripts/glossaire.py`) et tous les `glossaire_cours.py` sous `ifsi/`. Ni les essais, ni les autres périmètres. Au 26 décembre 2026 : 109 termes communs et 21 glossaires de cours, 1112 termes différents.
>
> ```
> {"format": 1, "perimetre": "IFSI", "ecrit_le": "2026-12-26",
>  "termes": [{"terme": "Ataxie", "motif": "(?i:ataxi)",
>              "definition": "Trouble de la coordination des mouvements.",
>              "sources": [{"titre": "Collège de Neurologie, …", "lien": null}]}]}
> ```
>
> - `motif` est le résultat de `_rx` (`_rx(p).pattern`), pas le motif écrit dans le glossaire : le site n'a plus ta fonction et l'utilise tel quel.
> - `sources` : titre et lien de chaque source, `null` sans lien.
>
> **Termes à plusieurs définitions : 131.** Le script ne choisit jamais seul.
> - Montre les définitions avec leur cours et leurs sources, conseilles-en une, et laisse l'étudiant choisir. Procède par petits lots.
> - Il peut aussi garder deux sens sous deux noms : « Dissection » d'une artère du cou et de l'aorte.
> - Garde ses choix dans un fichier, et ne repose la question que si une définition change.
> - Un terme sans choix n'est pas écrit dans le JSON, et le bilan le dit. Préviens l'étudiant : importer avant d'avoir fini retirerait du site des définitions déjà en ligne.
>
> **À signaler aussi**, sans rien décider :
> - 78 termes ont plusieurs motifs selon le cours. Propose celui à garder ;
> - 7 motifs servent à plusieurs termes, par exemple « Glaucome » et « Glaucome à angle fermé », ou « Parenchyme » et « Parenchyme pulmonaire ».
>
> Une définition écrite pour un cours s'affichera dans tous les cours du site : signale celles qui ne sont justes que dans leur cours.
>
> Tes cartes continuent d'utiliser le glossaire de leur cours : ce fichier est seulement pour le site. Il ne contient aucun texte de l'oral. Montre un plan avant de coder.

## 11. Questions ouvertes

Aucune. Toutes les questions ont reçu leur réponse : elles sont dans les décisions de la section 1.

- Q-1 à Q-8 : réponses reçues à la version précédente.
- Q-9, phrase de confidentialité de 4 cours : aucun traitement à part.
- Q-10, compléter tout le cours par les sources : niveau 4, plus tard (section 7).
- Q-11, dossier des exports à part : oui, avec des dossiers courts et des noms de fichiers complets.

## 12. Ce qui n'est pas vérifié

- Aucun agent réel n'a été lancé. Le comportement des rédacteurs et des relecteurs devant les nouveaux chemins se voit à l'essai du lot C.
- `ruff` n'a pas été lancé. Seuls les tests l'ont été, une fois.
- Les lectures de `fiche.json` à déplacer n'ont pas été comptées une par une.
- Le lien physique pour l'audio et la vidéo n'a pas été essayé sur les disques de la personne. Le type de disque n'a pas été relevé.
- Le rendu Markdown du site donnera-t-il le même HTML que celui du skill ? Non comparé.
- Le générateur de cartes accepte-t-il le cours complet tel quel ? Non essayé. Son script des collèges n'a pas été lu au-delà de son en-tête. `commun/fichiers.md` a été lu dans un seul des dossiers de ce dépôt.
- Où `diapos/support/` range le support converti : à relever au lot H.
- Les noms et les longueurs de la section 4.6 sont calculés par un script d'essai, pas par la future fonction. La racine des exports y est supposée juste sous le dossier de travail (67 caractères), ou de 50 caractères au plus. La racine proposée par défaut n'a pas été créée ni essayée. Le dossier final des réglages contient des parties variables : sa longueur réelle n'est pas mesurée.
- L'essai des chemins longs de la section 4.6 a été fait par la session qui coordonne, pas refait ici. Il porte sur un seul disque, deux programmes et deux navigateurs. Non essayé : Word, un lecteur audio ou vidéo, l'envoi par un outil de synchronisation, une archive ; un `.docx` ou un `.pptx` ouvert par un nom court dont l'extension n'a plus que trois lettres ; l'impression dans un dossier court quand le nom seul fait dépasser 259 (sans objet tant que la phase 3 passe par `produire`).
- Comment demander à Windows le nom court d'un fichier dont le chemin dépasse 259 caractères, et ce qu'il rend sur un volume sans noms courts : non essayé. C'est le premier test du lot E.
- L'impression à la main de `document.html`, laissé dans un dossier de cours long quand aucun navigateur n'est trouvé : non essayée.
- Le compte « 13 encadrés `**Écart**`, aucun `**Doute**` » dans les 48 cours vient de la session qui coordonne. Il n'a pas été refait ici : le contenu des cours n'a pas été lu.
- `controles/nombres.py:40-41` n'a pas été relu en entier : ce que devient le contrôle des nombres d'un encadré « Doute maintenu » est à voir au lot F.
- Qui porte encore la classe `.doute` une fois l'encadré parti (icône ❓, page d'écoute) : non cherché au-delà du `grep`.
- Le périmètre « IFSI » est supposé pour les 141 cours : ils ont tous le même organisme et relèvent de la seule règle d'`emplacements`. La personne ne l'a pas confirmé.
- Aucun rendu de l'encadré Écart d'un point ouvert n'a été fait. Où le placer pour un écart qui n'a pas de marque dans le texte n'a pas été essayé sur un vrai cours.
- Les supports retrouvés à côté des cours le sont par leur nom seul (133 sur 133). Que ce soit le même fichier n'est pas vérifié. Les autres documents donnés n'ont pas été comptés.
- Ce que sont `mots.txt`, `relecture-opus-*.md`, `diapos-mecanique.json` et les dossiers `sauvegarde-*` : non trouvé dans le code.
- `ecoute.json` contient-il des chemins à récrire à la migration ? Non lu.
- L'écoute des 2 cours écoutés est-elle complète ? Non vérifié : le compte de 3 cours définitifs en dépend.
- Ce que fait le site quand ses 48 dossiers sources ne sont plus à l'ancien endroit n'a pas été lu dans son code. D'où la consigne de ne pas le relancer pendant le gel.
- Comment savoir qu'une page d'écoute est servie, pour le refus de départ de la migration : non cherché.
- Les 2 entrées du registre qui n'ont pas de dossier parmi les 141 n'ont pas été regardées.
- Un PDF protégé par mot de passe et le site : non traité au-delà du champ `protege`.
- Les cas « audio seul » de la section 7 reposent sur la lecture du code, pas sur un essai.
- `installer.ps1`, `README.md` et `docs/index.html` n'ont pas été relus pour les noms de scripts.
- Le contenu des cours réels n'a pas été lu : seulement les noms et les tailles de fichiers, les clés JSON, et les valeurs des champs `partage`, `lien`, des champs qui font le nom (semestre, UE, type, numéro, titre) et des réglages.
- Les nouveaux noms de modules viennent de la première ligne de chaque fichier et de la liste de ses fonctions. Un nom peut mal dire un fichier que le lot I lira en entier : il le corrige alors dans ce plan avant de renommer.
- Qui, hors `pdf/`, importe `pdf/balises.py` : cherché par `grep`, personne. À confirmer au lot I avant de le laisser en phase 3.
- Le point 4 du test « frontière » (libellés de la table des types) peut toucher un message destiné à la personne en phase 2c : à ajuster au lot A.
- Le site utilise-t-il `manques` ou `ressource` ailleurs que dans le PDF ? Non cherché.
- Le gain d'un cours seul par workflow n'est pas chiffré : c'est la mesure du lot 0. Comment lire les tokens d'une session entière n'a pas été vérifié.
- `sonnet` à l'effort `medium` suffit-il pour titrer les diapos et comparer capture et page ? Non essayé : c'est l'essai du lot H.
- Les consignes des agents, une fois la procédure des étapes reçue, tiennent-elles sous 120 lignes ? Non compté.
- Un workflow peut-il s'arrêter sur une demande d'autorisation quand un agent lance un script de la phase 1 ? Non essayé (déjà ouvert dans la décision du 24 décembre).

- Dans les 48 cours rédigés, la ligne de `justification` qui vient d'une source se reconnaît-elle ? Non lu : d'où le repli sur la `justification` entière.
