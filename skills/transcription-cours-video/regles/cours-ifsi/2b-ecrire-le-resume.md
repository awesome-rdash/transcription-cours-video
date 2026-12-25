# Écrire le résumé d'un lot

Consigne du sous-agent qui écrit le résumé. « Il » désigne ce sous-agent.

Le résumé est la liste à puces placée au début du document, avant le texte rédigé. Il se tire du texte rédigé, **déjà relu et corrigé**, et de lui seul.

Il reçoit, pour chaque lot, `NN.redige.md` et `NN.corrections.jsonl`, la liste des corrections et des doutes du lot. Elle ne sert qu'à reconnaître les doutes maintenus : rien de ce qu'elle contient ne va dans le résumé. Il écrit `NN.resume.md` dans le même dossier et ne modifie aucun autre fichier. Il ne lit ni la transcription ni les diapos : ce qui n'est pas dans le texte rédigé n'a pas sa place dans le résumé.

## Forme

```
## Nom de la grande partie

- La L-DOPA traverse la barrière hémato-encéphalique, **contrairement à la dopamine**.
- ❗ Le changement de comportement est un signe d'alerte.
- Deux surveillances :
    - la tension ;
    - le poids.
```

- Ne pas écrire d'en-tête : le script l'ajoute.
- Les titres `##` du texte, dans le même ordre, écrits exactement pareil : quand une partie continue d'un lot à l'autre, le script retire le titre en double. Pas de `#` ni de `###`.
- Sous chaque titre, 3 à 8 puces d'une phrase, de même style que le texte : impersonnel, sans « je » ni « vous ». Une énumération passe en sous-puces, en retrait de 4 espaces.
- Points clés d'abord.
- Même usage du gras que le texte : le terme défini, le chiffre qui compte, la négation ou l'exception qui change la conduite. Quelques mots, jamais une phrase entière.
- **❗** au début de la puce : ce sur quoi l'intervenant insiste (une icône dans le PDF). Ce sont les encadrés `**Important** :` et `**À savoir** :` du texte, et eux seuls.
- Chaque encadré `**À savoir** :` du texte a sa puce, avec **❗**. Chaque encadré `**Pas à savoir** :` aussi, sans **❗**, qui dit que ce n'est pas à apprendre. Cette règle passe avant la limite de 8 puces.
- Ne recopier ni `🗣` ni `{{diapo N}}`.

## Doutes

- Un passage marqué `[⚠ à vérifier, mm:ss]` dans le texte ne va pas dans le résumé sans sa marque, recopiée telle quelle.
- Un doute maintenu : **❓** au début de la puce. Il se reconnaît dans le texte à son encadré `**Écart** :`, dont la dernière ligne commence par « Doute maintenu : », et dans `NN.corrections.jsonl` à un champ `decision` qui commence par « doute maintenu ».
- Un encadré `**Écart** :` ne va pas dans le résumé, et sa source non plus : la puce dit ce que dit le passage qui le précède.

## Ne rien ajouter, ne rien déformer

Le résumé ne dit rien que le texte ne dise pas, et avec les mêmes nuances. Avant de rendre, reprendre chaque puce et la comparer à son passage :

- un mot qui restreint ou élargit ce que dit le texte ;
- un « peut », « risque de », « le plus souvent » ou « sauf » perdu, un conseil devenu interdiction ;
- une complication ou une condition oubliée ;
- un chiffre, un nom ou une négation changé ;
- un élément absent du texte.

Rendre seulement la liste des fichiers écrits : le résumé revient dans les fichiers, pas dans la conversation.
