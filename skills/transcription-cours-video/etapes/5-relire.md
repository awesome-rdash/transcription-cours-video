# 5. Relire, préparer les doutes, résumer

Tout ce que la machine peut faire seule se fait ici, pour que la personne ne soit sollicitée qu'une fois, à l'étape 6.

## 5a. Relire et corriger

```
<py> <skill>/scripts/0-suivre-cours.py completer <cours>      # {"redaction_modele": "...", "redaction_effort": "...", "manques": ["12:00-13:30 inaudible"]}
<py> <skill>/scripts/5-controler-et-assembler.py controler <cours>
```

- `redaction_modele` : le modèle qui a rédigé. `redaction_effort` : seulement si l'utilisateur ou la session l'indique. `relecture_modele` : le modèle qui a fait la relecture complète, à remplir **une fois faite**, jamais avant. Tant qu'il est vide, les scripts refusent le PDF et la livraison.
- `manques` : ce que le document ne contient pas, passage inaudible ou enregistrement coupé au début ou à la fin (« l'enregistrement s'arrête à 05:00, pendant la diapo 6 »). Pour un mot non compris ou des questions de la salle inaudibles, dire que c'est le cas, sans les heures. Affiché en tête du texte et du résumé, sinon le lecteur croirait le cours complet.
- `intervenants`, s'il manque : les noms affichés sur la diapo de titre (ouvrir l'image, une planche est trop petite), au format de `references/formats/infos-json.md`. Si la personne dit remplacer celle de la diapo, le nom affiché va dans `auteurs_support`. Un nom seulement entendu est souvent mal écrit : ne pas l'écrire, le donner dans le bilan.
- `controler` : corriger tout ce qui est « À CORRIGER » ; examiner « À REGARDER », où un nombre absent de la source peut être une invention. Il ne lit pas le résumé, qui n'existe pas encore.

**Relecture complète par Opus, toujours.**

- **Avec le workflow de l'étape 4** : elle est déjà faite pour tous les lots absents d'`a_relire`. Lire ce que chaque relecteur a rendu (`relectures`). Le `controler` ci-dessus passe après elle : une fois suffit.
- **Sinon** : la faire faire maintenant, comme suit.

Un sous-agent Opus (`model: "opus"`) qui n'a pas rédigé, un pour trois lots au plus. Lui donner les chemins de `NN.md`, `NN.redige.md`, `NN.corrections.jsonl`, des images, de `travail/ressource.md`, des quatre fichiers de `references/redaction/`, de `references/formats/corrections-jsonl.md` et de `references/relecture-complete.md`, qui est sa consigne.

Lui dire aussi si `sources_externes` est activé : une partie de sa consigne en dépend.

Il corrige lui-même les fautes de rédaction, ajoute les doutes et les écarts dans `NN.corrections.jsonl`, et rend la liste de ce qu'il a fait. Il ne tranche rien : un doute de fond attend la personne (`etapes/6-trancher.md`). Après son passage, relancer `controler` ; si deux relecteurs ont noté le même écart, n'en garder qu'une ligne (`references/formats/corrections-jsonl.md`).

Sans Opus disponible, ou sans sous-agent qui n'a pas rédigé : écrire `"relecture_modele": "aucune"`, le dire dans le bilan, et vérifier au moins les dix passages au hasard de `5-controler-et-assembler.py echantillon <cours>`.

Ne garder comme doute ou écart que ce qui change un fait ou une conduite : une nuance de mots suit la diapo sans question (`references/formats/corrections-jsonl.md`).

## 5b. Enquêter

Dans cet ordre, car une source peut ajouter des doutes, qu'il faut alors réécouter aussi :

1. **Sources externes**, seulement si `sources_externes` est activé : suivre `references/sources-externes.md` pour les doutes, les écarts et les termes absents relevés par Opus.
2. **Deuxième lecture** de tous les points ouverts, si l'audio est là :

   ```
   <py> <skill>/scripts/3-transcrire-audio.py relire <cours>
   ```

   - Elle porte sur 30 s, 10 avant et 20 après : le découpage change, donc souvent le résultat aussi. Pour un trou sans parole, donner son début avec `--moments "32:34, 1:02:12"`, et un moment toutes les 20 s s'il est long. Si la relecture est vide ou bien plus courte que la première, relancer avec un moment décalé de 10 à 20 s.
   - Ne pas ajouter à `--mots` un terme trouvé dans une source : Whisper aurait tendance à l'entendre, et la lecture ne serait plus un indice indépendant.
   - Ajouter à `justification`, sur une nouvelle ligne (`\n`) : « Relecture automatique (<modèle>) : « … » », même si elle dit la même chose. Ne jamais remplacer le texte d'office : une relecture peut perdre de la parole ou en inventer (« Sous-titrage Société Radio-Canada » est une invention connue), et deux lectures identiques ne prouvent rien : le point reste à trancher par la personne.
   - Elle fait entendre un autre terme : le chercher à son tour dans les sources, si elles sont activées. Lui seul, et une seule fois.

Pas de troisième lecture d'office : elle est lente et ne tranche rien (voir la fin de `etapes/6-trancher.md`).

## 5c. Résumer

Le résumé s'écrit maintenant, d'après le texte relu : plus tôt, il reprendrait les fautes que la relecture vient de corriger. Deux agents Opus distincts, un pour trois lots au plus chacun.

**Avec l'outil Workflow**, s'il est disponible, pour les points 1 et 2 :

```
Workflow({scriptPath: "<skill>/workflows/resume.js", args: {"skill": "<skill>", "cours": "<cours>", "lots": ["01", "02"]}})
```

Mêmes règles pour `args` et l'attente qu'à l'étape 4 (`etapes/4-rediger.md`). `a_ecrire` et `a_relire` : relancer une fois avec ces seuls lots, puis finir avec des sous-agents s'il en reste. `relectures` : la liste rendue par chaque relecteur, à traiter au point 3. `resume_modeles` : pour le point 4.

**Sans lui**, deux sous-agents (`model: "opus"`) :

1. **Écrire.** Lui donner les chemins de `NN.redige.md`, de `NN.corrections.jsonl` et de `references/ecrire-le-resume.md`, qui est sa consigne. Rien d'autre : ni le lot, ni les diapos. Il écrit `NN.resume.md`.
2. **Relire**, par un sous-agent qui n'a pas écrit le résumé. Lui donner les chemins de `NN.redige.md`, `NN.resume.md`, `NN.corrections.jsonl`, de `references/ecrire-le-resume.md` et de `references/relire-le-resume.md`, qui est sa consigne. Il corrige le résumé là où il s'écarte du texte, et rend la liste de ses corrections.
3. **Un passage du texte qu'il signale** : le vérifier sur le lot et la diapo. Faute de rédaction : la corriger dans le texte et le résumé. Doute ou écart de fond : l'ajouter à `NN.corrections.jsonl`, avec sa marque dans le texte et le résumé (`references/formats/corrections-jsonl.md`), puis refaire 5b pour ce seul point. Passage fidèle au cours, que le relecteur trouve pourtant faux, dépassé ou contradictoire : ne rien changer, et le mettre dans le bilan (`etapes/8-livrer.md`), avec sa minute et la raison, en disant si elle vient d'une source ou des seules connaissances de l'IA.
4. Noter `resume_modele`, le modèle qui a écrit le résumé, avec `0-suivre-cours.py completer`.

La personne n'a pas à relire le résumé. Si elle le veut, elle lit `resume.md` et dit ses corrections dans la conversation : elles s'intègrent avec ses autres retours (6b, `etapes/6-trancher.md`).

Sans Opus disponible : un sous-agent Sonnet écrit le résumé, un autre sous-agent, qui ne l'a pas écrit, le relit, avec les mêmes consignes. Sans sous-agent du tout : l'écrire, puis comparer soi-même chaque puce au texte, et dire dans le bilan que le résumé n'a pas eu de relecteur distinct.

Relancer `controler`, puis assembler :

```
<py> <skill>/scripts/5-controler-et-assembler.py assembler <cours>
```
