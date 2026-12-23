# 5. Relire et préparer les doutes

Tout ce que la machine peut faire seule se fait ici, pour que la personne ne soit sollicitée qu'une fois, à l'étape 6.

## 5a. Repérer

```
<py> <skill>/scripts/0-suivre-cours.py completer <cours>      # {"redaction_modele": "...", "redaction_effort": "...", "manques": ["12:00-13:30 inaudible"]}
<py> <skill>/scripts/5-controler-et-assembler.py controler <cours>
```

- `redaction_modele` : le modèle qui a rédigé. `redaction_effort` : seulement si l'utilisateur ou la session l'indique. `relecture_modele` : le modèle qui a fait la relecture complète, à remplir **une fois faite**, jamais avant. Tant qu'il est vide, les scripts refusent le PDF et la livraison.
- `controler` : corriger tout ce qui est « À CORRIGER » ; examiner « À REGARDER », où un nombre absent de la source peut être une invention.

**Relecture complète par Opus, toujours.** Un sous-agent Opus (`model: "opus"`) qui n'a pas rédigé, un pour trois lots au plus. Lui donner les chemins de `NN.md`, `NN.redige.md`, `NN.resume.md`, `NN.corrections.jsonl`, des images, de `travail/ressource.md`, des cinq fichiers de `references/redaction/`, de `references/formats/corrections-jsonl.md` et de `references/relecture-complete.md`, qui est sa consigne.

Lui dire aussi si `sources_externes` est activé : une partie de sa consigne en dépend. Il rend une liste de points.

Vérifier chaque point sur le lot et l'image, corriger ce qui est une faute de rédaction, noter les écarts et les doutes dans `NN.corrections.jsonl`. Sans Opus disponible : écrire `"relecture_modele": "aucune"`, le dire dans le bilan, et vérifier au moins les dix passages au hasard de `5-controler-et-assembler.py echantillon <cours>`.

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

Pas de troisième lecture d'office : elle est lente et ne tranche rien (voir 6b, `etapes/6-trancher.md`).

Relancer `controler`, puis assembler :

```
<py> <skill>/scripts/5-controler-et-assembler.py assembler <cours>
```
