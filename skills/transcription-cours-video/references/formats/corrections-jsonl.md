# Corrections, doutes et écarts d'un lot : `NN.corrections.jsonl`

Dans `travail/lots/`, un objet JSON par ligne :

```
{"t": 6585, "type": "correction", "sujet": "terme", "origine": "syndrome de l'aïeul", "correction": "syndrome de Lyell", "justification": "diapo 112"}
{"t": 5056, "type": "doute", "sujet": "terme", "origine": "antagoniste partiel", "correction": "", "justification": "la diapo dit « agoniste partiel », l'audio ne permet pas de trancher"}
{"t": 3871, "type": "ecart", "sujet": "terme", "origine": "acide folinique", "correction": "gardé", "justification": "la ressource p. 12 dit « acide folique »"}
```

`t` en secondes (6585 pour 1:49:45). `sujet` : `terme`, `nom`, `chiffre`, `négation`, `formulation` ou `autre`.

- **`doute`** : on ne sait pas ce qui a été dit. Garder les mots entendus et mettre juste après, dans le texte rédigé, `[⚠ à vérifier, mm:ss]` (`h:mm:ss` après une heure, comme dans le lot). Le même moment va dans `t` : le contrôle compare les deux. Ne jamais deviner un chiffre, une dose ou un nom, même quand la bonne valeur semble connue.
- **`ecart`** : on sait ce qui a été dit, mais la ressource ou la diapo **contredit un fait ou une conduite** : chiffre, dose, nom, négation, condition, chose à faire. Garder les mots de l'intervenant et signaler l'écart. L'aligner en silence cacherait une information utile.
- **Un même écart, une seule ligne** : quand l'intervenant redit plus loin la même chose contre le même passage de la ressource (même diapo, même conduite), ne pas ajouter de ligne `ecart`. Garder la première et citer les autres moments dans sa `justification` (« redit à 52:54 et 1:03:19 »). Avant d'en ajouter une, relire celles des lots précédents. Une nuance qui change la conduite reste un écart à part.
- **Simple différence de mots** (« à haut risque » pour « à risque ») : ce n'est pas un écart. Prendre la formulation de la diapo, sans parenthèse ni question, et noter une ligne `correction` de sujet `formulation`. Des parenthèses et des questions pour chaque nuance rendraient le texte illisible et lasseraient la personne, qui répondrait sans lire aux vraies questions.

Doutes et écarts sont ensuite tranchés par la personne qui génère le document (champ `decision`, ajouté par `6-trancher-doutes.py noter`). Ne pas remplir ce champ soi-même. Donner dans `justification` ce qu'il faut pour décider vite, **une ligne par élément** (`\n` dans le JSON), chacune commençant par son origine, qui choisit l'icône de la page d'écoute : `Diapo 14 : …`, `Ressource p. 12 : …`, `Collège : …`, `Relecture automatique (<modèle>) : …`. Dire ce qui est incohérent, en phrases courtes. Ajouter `recommandation` : en une phrase, la réponse conseillée et pourquoi (« Suivre la diapo : … »). Elle conseille, elle ne tranche pas ; sans élément pour conseiller, la laisser absente. Si un document fourni autre que le support projeté (référentiel, polycopié) éclaire le point, le citer dans `sources`, comme décrit plus bas.

## Le champ `sources`

- `sources` : la liste des sources réellement ouvertes et utiles à ce point. `titre` : organisme, titre, année, dans cet ordre et séparés par des virgules (le PDF met le titre du document en italique), écrit de la même façon chaque fois. `page` (ou section) et `lien` si on les a.

```
"justification": "Diapo 14 : « 50 mg ».\nHAS : 50 mg par jour chez l'adulte.",
"recommandation": "Suivre la diapo : la HAS donne la même dose.",
"sources": [{"titre": "HAS, Titre de la recommandation, 2023", "page": "p. 12", "lien": "https://..."}]
```

## Le champ `ecart_source`

Ajouté par qui intègre les décisions de la personne (`references/integrer-les-retours.md`), jamais avant : c'est sa réponse qui dit s'il reste un écart. Sur chaque doute ou écart qui a une `decision` et des `sources`, sauf doute maintenu :

- `true` : une de ces sources contredit ce qui a été dit ou ce qui est retenu, ou y ajoute une condition ou une limite, **sur un fait ou une conduite** (dose, seuil, indication, chose à faire). Le texte le signale par un encadré `**Écart** :` (`references/redaction/3-mettre-en-valeur.md`) ;
- `false` : elles confirment ce qui a été dit et retenu, n'en diffèrent que par les mots, ou parlent d'un autre cas. Pas d'encadré : trop d'encadrés cacheraient les vrais écarts.
