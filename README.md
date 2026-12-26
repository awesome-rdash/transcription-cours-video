# transcription-cours-video

Skill Claude Code qui transcrit **en local** un cours, une conférence, une formation ou toute vidéo parlée, et en tire un texte rédigé avec les images des diapos, un résumé et la liste des corrections, réunis dans un PDF si tu le veux.

**En images** : [docs/index.html](docs/index.html), à ouvrir dans un navigateur. Les étapes, qui les fait, ce qui arrive aux passages douteux et comment lire le PDF.

Toutes les questions (vidéos à faire, droits, dossiers, PDF ou non…) sont posées en une fois, avant de commencer.

Prévois deux emplacements, sur le même disque, en local, hors Google Drive ou OneDrive :

- **dossier de travail** : ce que les scripts écrivent, avec l'audio et la vidéo ;
- **cours exportés** : ce que tu lis et ce que tu donnes, un dossier par cours. Le PDF, s'il est voulu, est le document à lire : résumé, texte, corrections. À côté, les images, le support, l'audio et la vidéo (qui n'y prennent aucune place en plus), et deux fichiers pour d'autres programmes. Chaque nom dit tout : `IFSI - S3 - UE 2.11 - CM 4 Médicaments du tube digestif - PDF transcrit.pdf`. Une racine courte, à la racine du disque par exemple, car Windows limite la longueur des chemins.

Les cours transcrits avec une version d'avant ce rangement sont à migrer une fois : Claude te montre ce qui changera, garde une sauvegarde, et peut tout remettre comme avant.

Tu peux aussi demander une copie ailleurs, sur une clé ou dans un dossier synchronisé, sans audio ni vidéo. Le PDF peut y aller seul.

Pour un site ou un autre programme, « Données du cours » (`.json`) réunit tout le cours : informations, texte par diapo, points douteux et leurs sources, paroles horodatées, noms des autres fichiers. Pour un générateur de cartes, « Cours pour les cartes » (`.md`) donne le texte rangé par page du support de l'intervenant, quand il y a un PDF.

Tu peux fixer une règle par type de contenu, par exemple « mes cours de la fac : toujours ici, dans le dossier du semestre et de l'UE ». Dis-le à Claude, il la garde dans tes réglages et ne repose plus la question.

Le PDF est facultatif. Sa version définitive demande que la personne qui le génère ait tranché chaque passage douteux ; un doute qu'elle maintient y est signalé dans un encadré. Avant cela, elle peut en demander une version provisoire : son nom, sa page de garde et le bas de chaque page le disent, et chaque point pas encore tranché y a un encadré « Écart » qui finit par « Pas de décision humaine prise. ». Pour écrire le texte, chaque tâche a son modèle : Sonnet rédige, un Opus qui n'a pas rédigé relit tout le texte contre la transcription et les diapos et corrige les fautes de rédaction, un autre écrit le résumé d'après le texte relu, un troisième relit ce résumé. Ces agents sont lancés par des workflows de Claude Code quand ils sont disponibles, sinon un par un. Pour plusieurs cours, un seul lancement les mène tous jusqu'au texte prêt à écouter, dix à la fois au plus. Le PDF peut être protégé par un mot de passe. L'essentiel y est en gras, et les mises en garde, points importants et points à savoir ou pas à savoir sont dans des encadrés avec une icône. La page de garde donne le plan du cours. Ce qui est propre au document est dans la fiche technique, en deuxième page. La troisième est une notice : les étapes et qui les fait (ordinateur, IA, humain).

Deux choix :

- **modèle de transcription** : `large-v3-turbo`, par défaut, plus rapide mais avec un risque d'erreurs ; ou `large-v3` (3,1 Go), meilleur sur certains termes, mais qui saute parfois des passages ou en invente, bien plus lent et qui demande une carte graphique. Dans les deux cas, un passage douteux est relu une deuxième fois ;
- **niveau de relecture**, 3 par défaut, que tu peux changer plus tard. À tous les niveaux, l'IA relit tout le texte et les passages douteux sont réécoutés par la machine. **1, rapide** : rien n'est attendu de toi, et chaque point non tranché reste montré. **2, courant** : tu écoutes aussi tout le cours. **3, complet** : en plus, des sources externes sont consultées. Aux niveaux 2 et 3, le document reste provisoire tant que tu n'as pas tout écouté.

**Les sources externes** : les doutes et les termes techniques absents des diapos sont cherchés dans des sources fiables : d'abord celles de tes réglages (par exemple ton dossier de collèges de médecine), puis la HAS et les sociétés savantes, et PubMed Central en dernier. Toute autre source attend ton accord. Claude te dit lesquelles serviraient avant de commencer. La page 2 du PDF liste celles qui ont été consultées, même sans résultat, et celles qui sont citées. Si l'une d'elles contredit ou complète un fait que tu as tranché, un encadré **Écart** le dit à cet endroit du texte : l'oral, la source, ce que tu as retenu.

**L'écoute** : à la fin, une page s'ouvre avec l'audio, les diapos et le texte. Elle peut ne montrer que les doutes, à tout niveau : tu réécoutes chaque passage et tu cliques ta réponse. Tu peux aussi y écouter tout le cours, corriger le texte paragraphe par paragraphe, directement dans sa mise en forme, en ajouter, envoyer à la diapo voisine un paragraphe dit trop tôt ou trop tard, et laisser une note à Claude : une précision à ajouter, une demande. Quand tu cliques sur « J'ai fini », Claude reporte tes retours dans le texte et le résumé, avec tes mots, corrige la même erreur là où elle revient, et ne change rien d'autre. Tu peux t'arrêter et continuer plus tard, même après avoir fermé Claude : un raccourci sur le Bureau (Windows) ouvre la liste de tes cours, avec l'avancement de chacun. Tu dis ensuite à Claude « reprends les cours écoutés ». Sans écoute du cours, les fichiers et le PDF disent « Pas de relecture humaine » ; une écoute partielle est indiquée.

C'est toujours toi qui tranches.

**Titre faux, cours à cheval sur deux vidéos** : après un changement d'emploi du temps, une vidéo peut contenir un autre cours que celui de son titre, ou la fin de l'un et le début du suivant. Claude compare le contenu de chaque vidéo à son titre avant de rédiger, te montre ce qu'il a trouvé dans un tableau et te demande ton avis. Chaque cours réel a ensuite son document, recomposé dans l'ordre, qui dit de quelles vidéos et de quelles minutes il vient. Une vidéo pas encore vérifiée ne peut pas être rédigée.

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

L'audio n'en sort pas, et la page d'écoute non plus. Il est toujours gardé dans le dossier de travail ; la vidéo peut être supprimée à la fin. Le texte transcrit et les images des diapos sont lus par Claude pour corriger et rédiger, donc envoyés à Anthropic. Vérifie que l'accord de l'intervenant le permet. Les sources externes, si tu les actives, envoient aussi quelques termes à un moteur de recherche, sans nom ni extrait du cours.

## Développer

`installer.ps1` lie ce dépôt à `~/.claude/skills`.

Avant de modifier le skill, lire `CLAUDE.md`, puis dans `conception/` : `architecture.md` (où se range chaque chose), la recette du cas dans `recettes/`, et `verifier.md` (tests, style, documentation, version).

Les crédits affichés dans le PDF (auteur, dépôt, lien de don) sont dans `skills/transcription-cours-video/credits.json`.

Licence MIT, pour l'outil seulement : les cours restent à leurs auteurs.
