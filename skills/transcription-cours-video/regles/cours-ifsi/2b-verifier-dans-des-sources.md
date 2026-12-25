# Vérifier les doutes et les termes dans des sources fiables

Partie « Enquêter » de `etapes/2b-mener-la-relecture.md`, faite au niveau de relecture 3, **avant** la deuxième lecture : un doute ajouté ici sera réécouté avec les autres. Elle porte sur les points affichés par `2c-trancher-doutes.py lister` et sur les termes techniques décrits plus bas. Elle aide la personne à trancher, elle ne tranche pas : une source dit ce qui est **exact**, pas ce qui a été **dit**. Si l'intervenant s'est trompé, ses mots restent dans le texte et l'écart est signalé.

## Où chercher

Dans cet ordre. Passer à la suite seulement si ce qui précède ne répond pas au point :

1. les documents donnés par la personne pour ce cours (`sources/ressource.md`) ;
2. les `sources` de `~/.transcription-cours-video/reglages.json` dont `pour` correspond au contenu, les collèges d'enseignants en premier ;
3. la liste du sujet :
   - **Médecine et soins** :
     1. la HAS, les sociétés savantes françaises, puis européennes (ESC, ERC…), et le référentiel du collège de la spécialité s'il est en accès libre sur son site ;
     2. pour un médicament (dose, contre-indication, interaction) : le résumé des caractéristiques du produit sur la base de données publique des médicaments, l'ANSM, l'EMA ;
     3. en dernier, PubMed Central.
   - **Premiers secours** : les recommandations et références techniques nationales du ministère de l'Intérieur, puis l'ERC et l'ILCOR.
   - **Droit, règlements** : Légifrance.

**Un dossier de collèges** : trouver le chapitre par l'index du dossier ou les noms de fichiers, puis y chercher par mots, avec les synonymes et les sigles. Un point peut relever d'une autre spécialité que le cours (un AVC cité dans un cours de cardiologie) : ouvrir aussi ce collège. Dans un texte scanné, vérifier un chiffre sur la page du PDF : la reconnaissance se trompe.

**Une source des réglages ne s'écarte pas.** La personne l'a choisie : l'utiliser telle quelle, quels que soient sa provenance ou un filigrane, et ne jamais dire à un sous-agent de s'en passer. Fichier absent ou illisible : le signaler. Un référentiel payant qui n'y est pas : demander à la personne si elle l'a, ne pas le chercher ailleurs.

## Une source hors de cette liste

Université, manuel, revue, site d'un autre organisme : ne pas la citer, ni dans `justification` ni dans `sources`, tant que la personne ne l'a pas approuvée. La lui proposer, avec son titre, son adresse et le point qu'elle éclaire : à la question 11 de `references/questions-de-depart.md` si le besoin est connu d'avance, sinon dans le bilan (`signaler`, dans un workflow). En attendant, le point est sans source. Approuvée : l'ajouter à `sources` dans les réglages (`references/formats/reglages-json.md`), puis compléter le point.

Ne se proposent même pas : forum, blog, site commercial, fiche d'étudiant, Wikipédia, réponse d'une IA, ni ce que Claude sait déjà. Ils peuvent mener à une source, pas la remplacer.

## Comment

- Chercher par termes (« dose lévothyroxine initiation sujet âgé »). Ne mettre dans la recherche ni nom de l'intervenant ou de l'organisme, ni titre du cours, ni phrase de la transcription.
- **Ouvrir la page et y lire le passage.** Un extrait de moteur de recherche ne suffit pas, et une référence ne se cite jamais de mémoire.
- Vérifier que la source parle du même cas : population, indication, voie, unité. Relever l'année : si la recommandation a changé depuis la vidéo, le dire, l'écart vient peut-être de là.
- Deux sources fiables qui se contredisent : citer les deux.
- Une source qui confirme la diapo contre l'oral, ou l'inverse, rend une lecture probable ; elle ne prouve pas ce qui a été dit.

## Termes techniques

La diapo ou un document vérifie déjà les termes qui y figurent. Chercher les autres, relevés par Opus pendant la relecture complète : médicaments, molécules, maladies, examens et sigles du texte rédigé qui ne sont **ni sur une diapo, ni dans `sources/ressource.md`**. Vérifier que chacun existe, s'écrit ainsi et a un sens à cet endroit.

- Terme trouvé, qui convient : ne rien noter.
- Terme introuvable, ou très proche d'un autre qui conviendrait mieux : ajouter une ligne `doute` dans `NN.corrections.jsonl`, avec la source, et la marque `[⚠ à vérifier, <heure>]` dans le texte (`<regles>/2a-rediger-1-situer.md`). Exemple de `justification` : « introuvable dans la base publique des médicaments, qui connaît « … » ». Ne rien corriger d'office.
- Un terme réel peut quand même être le mauvais : seule l'écoute dit ce qui a été prononcé. Ne pas écrire qu'un terme est « confirmé » parce qu'il existe.

## Noter

Pour un point déjà listé, compléter dans `NN.corrections.jsonl` sa ligne, sans toucher aux autres champs :

- `recommandation` : la mettre à jour si la source change le conseil ;
- `sources` : la source ouverte, et dans son `apport` ce qu'elle dit de ce point, sans rien ajouter à `justification` (« Le champ `sources` », dans `references/formats/corrections-jsonl.md`).

Les sources s'affichent avec le point, et leur liste sur la fiche technique, en page 2 du PDF.

Rien de fiable trouvé : ajouter à `justification` « Aucune source fiable trouvée. » C'est un résultat, à dire à la personne tel quel.

Ne remplir ni `decision` ni `ecart_source`, et ne rien ajouter au texte rédigé ni au résumé. Une source n'entre dans le texte qu'après la décision de la personne, dans un encadré `**Écart** :` (`<regles>/2c-integrer-les-retours.md`). Dire donc dans `apport` la valeur ou la conduite exacte que donne la source, en gras, et dans `titre` son titre complet : l'encadré les reprend, et un export provisoire les montre tels quels.

**La liste des sources consultées**, à la fin : écrire `travail/sources-consultees.json` (`references/formats/sources-consultees-json.md`), avec chaque source ouverte, même sans résultat. Le fichier existe déjà : ajouter aux nombres des sources qui y sont, ajouter les nouvelles, garder les autres, sans recompter un point déjà compté. Il dit que la recherche a été faite : ne pas l'écrire sans elle.
