# Corrections, doutes et écarts d'un lot : `NN.corrections.jsonl`

Dans `travail/lots/`, un objet JSON par ligne :

```
{"t": 6585, "type": "correction", "sujet": "terme", "origine": "syndrome de l'aïeul", "correction": "syndrome de Lyell", "justification": "diapo 112"}
{"t": 5056, "type": "doute", "sujet": "terme", "origine": "antagoniste partiel", "correction": "", "justification": "la diapo dit « agoniste partiel », l'audio ne permet pas de trancher"}
{"t": 3871, "type": "ecart", "sujet": "terme", "origine": "acide folinique", "correction": "gardé", "justification": "la ressource p. 12 dit « acide folique »"}
```

`t` en secondes (6585 pour 1:49:45). `sujet` : `terme`, `nom`, `chiffre`, `négation`, `formulation` ou `autre`. Ce qui distingue une correction, un doute et un écart : « Doute, écart ou différence de mots », dans `<regles>/2a-rediger-1-situer.md`.

Doutes et écarts sont ensuite tranchés par la personne qui génère le document (champ `decision`, ajouté par `2c-trancher-doutes.py noter`). Ne pas remplir ce champ soi-même. Donner dans `justification` ce qu'il faut pour décider vite, **une ligne par élément** (`\n` dans le JSON), chacune commençant par son origine, qui choisit l'icône de la page d'écoute : `Diapo 14 : …`, `Ressource p. 12 : …`, `Relecture automatique (<modèle>) : …`. Dire ce qui est incohérent, en phrases courtes. Ajouter `recommandation` : en une phrase, la réponse conseillée et pourquoi (« Suivre la diapo : … »). Elle conseille, elle ne tranche pas ; sans élément pour conseiller, la laisser absente. Si un document fourni autre que le support projeté (référentiel, polycopié) éclaire le point, le citer dans `sources`, comme décrit plus bas.

## Le champ `sources`

La liste des sources réellement ouvertes et utiles à ce point :

- `titre`, obligatoire : organisme, titre complet, année, dans cet ordre et séparés par des virgules (le PDF met le titre du document en italique), écrit de la même façon chaque fois : un encadré `**Écart** :` le recopie ;
- `page` (ou section) et `lien`, si on les a ;
- `apport` : ce que cette source dit de ce point, en une phrase reformulée, la valeur ou la conduite en gras, 400 caractères au plus. Jamais un passage recopié. Il s'affiche avec la source, dans la page d'écoute et dans les corrections : ne pas le répéter dans `justification`. Les cours plus anciens ne l'ont pas : leur `justification` le dit.

```
"justification": "Diapo 14 : « 50 mg ».",
"recommandation": "Suivre la diapo : la HAS donne la même dose.",
"sources": [{"titre": "HAS, Titre de la recommandation, 2023", "page": "p. 12", "lien": "https://...",
             "apport": "La dose est de **50 mg** par jour chez l'adulte."}]
```

## Le champ `ecart_source`

Ajouté par qui intègre les décisions de la personne (`<regles>/2c-integrer-les-retours.md`), jamais avant : c'est sa réponse qui dit s'il reste un écart. Sur chaque doute ou écart qui a une `decision` et des `sources`, sauf doute maintenu, qui a toujours son encadré :

- `true` : une de ces sources contredit ce qui a été dit ou ce qui est retenu, ou y ajoute une condition ou une limite, **sur un fait ou une conduite** (dose, seuil, indication, chose à faire). Le texte le signale par un encadré `**Écart** :` (`references/formats/texte-de-travail.md`) ;
- `false` : elles confirment ce qui a été dit et retenu, n'en diffèrent que par les mots, ou parlent d'un autre cas. Pas d'encadré : trop d'encadrés cacheraient les vrais écarts.
