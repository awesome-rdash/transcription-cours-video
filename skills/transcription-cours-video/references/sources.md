# Vérifier les doutes et les termes dans des sources fiables

Étape 5b, faite si la personne a activé les sources externes, **avant** la deuxième lecture : un doute ajouté ici sera réécouté avec les autres. Elle porte sur les points affichés par `6-trancher-doutes.py lister` et sur les termes techniques décrits plus bas. Elle aide la personne à trancher, elle ne tranche pas : une source dit ce qui est **exact**, pas ce qui a été **dit**. Si l'intervenant s'est trompé, ses mots restent dans le texte et l'écart est signalé.

## Où chercher

D'abord les documents donnés par la personne (`travail/ressource.md`), puis les `sources` de `~/.transcription-cours-video/reglages.json` dont `pour` correspond au contenu, puis, selon le sujet :

- **Médecine et soins** :
  1. le référentiel du collège national des enseignants de la spécialité (édition la plus récente), souvent en accès libre sur le site du collège ou de la société savante ;
  2. les recommandations de la HAS et des sociétés savantes françaises, puis européennes ;
  3. pour un médicament (dose, contre-indication, interaction) : le résumé des caractéristiques du produit sur la base de données publique des médicaments, et l'ANSM.
- **Premiers secours** : les recommandations et références techniques nationales du ministère de l'Intérieur, puis l'ERC et l'ILCOR.
- **Droit, règlements** : Légifrance.
- **Autre domaine** : l'organisme qui fait autorité, le texte officiel ou le manuel de référence.

Ne comptent pas comme source : forum, blog, site commercial, fiche d'étudiant, Wikipédia, réponse d'une IA, ni ce que Claude sait déjà. Ils peuvent mener à une source, pas la remplacer. Référentiel payant : ne pas en chercher de copie pirate, demander à la personne si elle l'a.

## Comment

- Chercher par termes (« dose lévothyroxine initiation sujet âgé »). Ne mettre dans la recherche ni nom de l'intervenant ou de l'organisme, ni titre du cours, ni phrase de la transcription.
- **Ouvrir la page et y lire le passage.** Un extrait de moteur de recherche ne suffit pas, et une référence ne se cite jamais de mémoire.
- Vérifier que la source parle du même cas : population, indication, voie, unité. Relever l'année : si la recommandation a changé depuis la vidéo, le dire, l'écart vient peut-être de là.
- Deux sources fiables qui se contredisent : citer les deux.
- Une source qui confirme la diapo contre l'oral, ou l'inverse, rend une lecture probable ; elle ne prouve pas ce qui a été dit.

## Termes techniques

La diapo ou un document vérifie déjà les termes qui y figurent. Chercher les autres, relevés par Opus à l'étape 5a : médicaments, molécules, maladies, examens et sigles du texte rédigé qui ne sont **ni sur une diapo, ni dans `travail/ressource.md`**. Vérifier que chacun existe, s'écrit ainsi et a un sens à cet endroit.

- Terme trouvé, qui convient : ne rien noter.
- Terme introuvable, ou très proche d'un autre qui conviendrait mieux : ajouter une ligne `doute` dans `NN.corrections.jsonl`, avec la source, et la marque `[⚠ à vérifier, <heure>]` dans le texte (`references/redaction.md`). Exemple de `justification` : « introuvable dans la base publique des médicaments, qui connaît « … » ». Ne rien corriger d'office.
- Un terme réel peut quand même être le mauvais : seule l'écoute dit ce qui a été prononcé. Ne pas écrire qu'un terme est « confirmé » parce qu'il existe.

## Noter

Pour un point déjà listé, compléter dans `NN.corrections.jsonl` sa ligne, sans toucher aux autres champs :

- `justification` : ajouter une ligne (`\n`) qui dit ce que dit la source, en une phrase reformulée ;
- `recommandation` : la mettre à jour si la source change le conseil ;
- `sources` : la liste des sources réellement ouvertes et utiles à ce point. `titre` : organisme, titre, année, écrit de la même façon chaque fois. `page` (ou section) et `lien` si on les a.

```
"justification": "Diapo 14 : « 50 mg ».\nHAS : 50 mg par jour chez l'adulte.",
"recommandation": "Suivre la diapo : la HAS donne la même dose.",
"sources": [{"titre": "HAS, Titre de la recommandation, 2023", "page": "p. 12", "lien": "https://..."}]
```

Les sources s'affichent avec le point, et leur liste sur la fiche technique, en page 2 du PDF.

Rien de fiable trouvé : ajouter à `justification` « Aucune source fiable trouvée. » C'est un résultat, à dire à la personne tel quel.

Ne pas remplir `decision`, et ne rien ajouter au texte rédigé ni au résumé. Seule exception : l'encadré `**Doute** :` d'un doute maintenu peut citer la source.
