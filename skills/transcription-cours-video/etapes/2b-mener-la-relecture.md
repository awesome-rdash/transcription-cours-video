# 2b. Relire, préparer les doutes, résumer, dater

Tout ce que la machine peut faire seule se fait ici, pour que la personne ne soit sollicitée qu'une fois (`etapes/2c-trancher-les-points.md`).

## Les niveaux de relecture

La personne choisit le `niveau` au départ (`etapes/0-preparer-le-cours.md`) ; `0-suivre-cours.py montrer <cours>` l'affiche. Chacun ajoute une passe au précédent :

| Niveau | Passes |
|---|---|
| 1. Rapide | contrôles automatiques ; relecture complète par Opus ; seconde écoute, par Whisper, des passages douteux ; résumé écrit, puis relu. Aucune écoute humaine prévue |
| 2. Courant | + écoute de tout le cours par la personne (`etapes/2c-trancher-les-points.md`) |
| 3. Complet, par défaut | + vérification des doutes, des écarts et des termes absents dans des **sources externes**. « Activées » veut dire : niveau 3 |

**L'ordre réel**, quel que soit le niveau : contrôles, relecture par Opus, sources externes, seconde écoute, résumé, heures des paragraphes, assemblage, écoute humaine et reprise (`etapes/2c-trancher-les-points.md`). À tout niveau, un point à trancher garde le cours provisoire, et la personne peut y répondre quand elle veut. Aux niveaux 2 et 3, il l'est aussi tant que l'écoute n'est pas finie.

**Changer de niveau** : `0-suivre-cours.py completer <cours>` avec `{"niveau": 2}`, par exemple, puis ce que dit la liste, et `2b-assembler-pivot.py` en dernier :

- monter à 2 : rien à refaire, le cours attend l'écoute ;
- monter à 3 un cours déjà relu : faire seulement le point 1 d'« Enquêter », puis le point 2 pour les doutes ajoutés. Le relecteur n'a pas listé les termes absents des diapos : les relever soi-même dans le texte ;
- baisser : la personne n'attend plus cette passe. Ce qui a déjà été fait reste écrit dans les documents.

## Relire et corriger

```
<py> <skill>/scripts/0-suivre-cours.py completer <cours>      # {"redaction_modele": "...", "redaction_effort": "...", "manques": ["12:00-13:30 inaudible"]}
<py> <skill>/scripts/2b-controler-lots.py controler <cours>
```

- `redaction_modele` : le modèle qui a rédigé. `redaction_effort` : seulement si l'utilisateur ou la session l'indique. `relecture_modele` : le modèle qui a fait la relecture complète, à remplir **une fois faite**, jamais avant. Tant qu'il est vide, `2b-assembler-pivot.py` refuse, donc ni export, ni PDF, ni livraison.
- `manques` : ce que le document ne contient pas, passage inaudible ou enregistrement coupé au début ou à la fin (« l'enregistrement s'arrête à 05:00, pendant la diapo 6 »). Pour un mot non compris ou des questions de la salle inaudibles, dire que c'est le cas, sans les heures. Affiché en tête du texte et du résumé, sinon le lecteur croirait le cours complet.
- `intervenants`, s'il manque : les noms affichés sur la diapo de titre (ouvrir l'image, une planche est trop petite), au format de `references/formats/fiche-du-cours.md`. Si la personne dit remplacer celle de la diapo, le nom affiché va dans `auteurs_support`. Un nom seulement entendu est souvent mal écrit : ne pas l'écrire, le donner dans le bilan.
- `controler` : corriger tout ce qui est « À CORRIGER » ; examiner « À REGARDER », où un nombre absent de la source peut être une invention. Il ne lit pas le résumé, qui n'existe pas encore.

**Relecture complète par Opus, toujours.**

- **Avec le workflow de `etapes/2a-rediger-les-lots.md`** : elle est déjà faite pour tous les lots absents d'`a_relire`. Lire ce que chaque relecteur a rendu (`relectures`). Le `controler` ci-dessus passe après elle : une fois suffit.
- **Sinon** : la faire faire maintenant, selon « Relire le texte » dans `references/travailler-sans-workflow.md`, qui dit aussi quoi faire si Opus n'est pas disponible.

Si deux relecteurs ont noté le même écart, n'en garder qu'une ligne (`<regles>/2a-rediger-1-situer.md`).

Ne garder comme doute ou écart que ce qui change un fait ou une conduite : une nuance de mots suit la diapo sans question (`<regles>/2a-rediger-1-situer.md`).

## Enquêter

Dans cet ordre, car une source peut ajouter des doutes, qu'il faut alors réécouter aussi :

1. **Sources externes**, au niveau 3 seulement : suivre `<regles>/2b-verifier-dans-des-sources.md` pour les doutes, les écarts et les termes absents relevés par Opus, jusqu'à la liste des sources consultées.
2. **Deuxième lecture** de tous les points ouverts, si l'audio est là :

   ```
   <py> <skill>/scripts/2b-reecouter-passages.py <cours>
   ```

   - Elle porte sur 30 s, 10 avant et 20 après : le découpage change, donc souvent le résultat aussi. Pour un trou sans parole, donner son début avec `--moments "32:34, 1:02:12"`, et un moment toutes les 20 s s'il est long. Si la relecture est vide ou bien plus courte que la première, relancer avec un moment décalé de 10 à 20 s.
   - Ne pas ajouter à `--mots` un terme trouvé dans une source : Whisper aurait tendance à l'entendre, et la lecture ne serait plus un indice indépendant.
   - Ajouter à `justification`, sur une nouvelle ligne (`\n`) : « Relecture automatique (<modèle>) : « … » », même si elle dit la même chose. Ne jamais remplacer le texte d'office : une relecture peut perdre de la parole ou en inventer (« Sous-titrage Société Radio-Canada » est une invention connue), et deux lectures identiques ne prouvent rien : le point reste à trancher par la personne.
   - Elle fait entendre un autre terme : le chercher à son tour dans les sources, si elles sont activées. Lui seul, et une seule fois.
   - **Whisper ne doit pas tourner pour l'instant**, ou n'a pas pu finir, alors qu'il reste un point ouvert ou un trou à réécouter : `0-suivre-cours.py completer <cours>` avec `{"reecoute_a_faire": true}`. Le cours reste provisoire. Plus tard, avant que la personne n'écoute ce cours : faire ce point 2, puis `completer` avec `{"reecoute_a_faire": false}`, et seulement ensuite `2b-controler-lots.py controler` et `2b-assembler-pivot.py`. Ne jamais mettre `false` sans avoir réécouté, sauf s'il ne reste ni point ouvert ni trou.

Pas de troisième lecture d'office : elle est lente et ne tranche rien (voir la fin de `etapes/2c-trancher-les-points.md`).

## Résumer

Le résumé s'écrit maintenant, d'après le texte relu : plus tôt, il reprendrait les fautes que la relecture vient de corriger. Deux agents Opus distincts, un pour trois lots au plus chacun.

**Avec l'outil Workflow**, s'il est disponible, pour les points 1 (écrire) et 2 (relire) :

```
Workflow({scriptPath: "<skill>/workflows/2b-resumer-lots.js", args: {"skill": "<skill>", "regles": "<regles>", "cours": "<cours>", "lots": ["01", "02"]}})
```

Mêmes règles pour `args` et l'attente que dans `etapes/2a-rediger-les-lots.md`. `a_ecrire` et `a_relire` : relancer une fois avec ces seuls lots, puis finir avec des sous-agents s'il en reste. `relectures` : la liste rendue par chaque relecteur, à traiter au point 3. `resume_modeles` : pour le point 4.

**Sans lui** : selon « Résumer » dans `references/travailler-sans-workflow.md`.

Puis, dans les deux cas :

3. **Un passage du texte que le relecteur signale** : le vérifier sur le lot et la diapo. Faute de rédaction : la corriger dans le texte et le résumé. Doute ou écart de fond : l'ajouter à `NN.corrections.jsonl`, avec sa marque dans le texte et le résumé (`<regles>/2a-rediger-1-situer.md`, `references/formats/corrections-jsonl.md`), puis refaire « Enquêter » pour ce seul point. Passage fidèle au cours, que le relecteur trouve pourtant faux, dépassé ou contradictoire : ne rien changer, et le mettre dans le bilan (`etapes/3-exporter-le-cours.md`), avec sa minute et la raison, en disant si elle vient d'une source ou des seules connaissances de l'IA.
4. Noter `resume_modele`, le modèle qui a écrit le résumé, avec `0-suivre-cours.py completer`.

La personne n'a pas à relire le résumé. Si elle le veut, elle lit les `travail/lots/NN.resume.md` et dit ses corrections dans la conversation : elles s'intègrent avec ses autres retours (« Intégrer ses retours », `etapes/2c-trancher-les-points.md`).

## Dater les paragraphes

Le site allume le texte pendant l'écoute : il lui faut l'heure de chaque paragraphe. Un agent Sonnet la note, à part du texte, qu'il ne change pas. **Après la relecture par Opus et « Enquêter », jamais avant** : ni le rédacteur ni le relecteur n'ont à s'occuper des heures. En même temps que le résumé, si l'on veut.

```
Workflow({scriptPath: "<skill>/workflows/2b-dater-paragraphes.js", args: {"skill": "<skill>", "py": "<py>", "cours": "<cours>", "lots": ["01", "02"]}})
```

`lots` : tous. Un paragraphe déjà daté n'est pas refait. `a_dater` : relancer une fois avec ces seuls lots, puis finir avec des sous-agents s'il en reste. Sans l'outil Workflow : « Dater » dans `references/travailler-sans-workflow.md`. Une heure manquante ne bloque rien : le dire dans le bilan.

## Assembler

Relancer `2b-controler-lots.py controler`, puis :

```
<py> <skill>/scripts/2b-assembler-pivot.py <cours>
```

Il écrit `pivot.json`, que lisent tous les exports (`references/formats/pivot-json.md`). « pivot.json pas écrit » : faire ce que la ligne demande, puis relancer. Des heures « à noter » : un texte a changé depuis ; refaire « Dater les paragraphes » avec les lots cités, puis relancer. « Jamais notées », pour un cours fait avant cette étape : ne les noter que si la personne le demande.
