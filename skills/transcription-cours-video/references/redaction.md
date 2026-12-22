# Corriger et rédiger un lot

Entrée : `travail/lots/NN.md`. Sorties, dans le même dossier : `NN.redige.md`, `NN.resume.md`, `NN.corrections.jsonl` (vide si rien à signaler). Ne pas écrire d'en-tête : le script l'ajoute.

## 1. Situer

Pour chaque diapo du lot, savoir ce qu'elle affiche : lire `texte de la diapo` s'il est là, sinon regarder l'image. Chercher dans `travail/ressource.md` les pages correspondantes (recherche par mots, sans tout lire).

## 2. Corriger la reconnaissance vocale

Le modèle écrit ce qui sonne pareil : « syndrome de l'aïeul » pour « syndrome de Lyell ». Corriger seulement si l'erreur est **évidente** : le son correspond, et la diapo, la ressource ou la phrase elle-même confirme.

Écrire une ligne dans `NN.corrections.jsonl` pour chaque correction qui touche un terme technique, un nom, un chiffre ou une négation. Les fautes d'accord et la ponctuation se corrigent sans le noter.

```
{"t": 6585, "type": "correction", "sujet": "terme", "origine": "syndrome de l'aïeul", "correction": "syndrome de Lyell", "justification": "diapo 112"}
{"t": 5056, "type": "doute", "sujet": "terme", "origine": "antagoniste partiel", "correction": "", "justification": "la diapo dit « agoniste partiel », l'audio ne permet pas de trancher"}
{"t": 3871, "type": "ecart", "sujet": "terme", "origine": "acide folinique", "correction": "gardé", "justification": "la ressource p. 12 dit « acide folique »"}
```

`t` en secondes (6585 pour 1:49:45). `sujet` : `terme`, `nom`, `chiffre`, `négation` ou `autre`.

- **`doute`** : on ne sait pas ce qui a été dit. Garder les mots entendus et mettre juste après, dans le texte rédigé, `[⚠ à vérifier, mm:ss]` (`h:mm:ss` après une heure, comme dans le lot). Le même moment va dans `t` : le contrôle compare les deux. Ne jamais deviner un chiffre, une dose ou un nom, même quand la bonne valeur semble connue.
- **`ecart`** : on sait ce qui a été dit, mais la ressource ou la diapo dit autre chose. Garder les mots de l'enseignant dans le texte, avec une courte note : *(la diapo indique : …)*. L'aligner en silence cacherait une information utile.

## 3. Rédiger

Remettre l'oral en texte clair, à la place de l'enseignant et non à propos de lui : « La dose se diminue par paliers », pas « L'enseignant explique que… ».

**Retirer** : hésitations, faux départs, répétitions, tics, logistique (micro, pause, appel, dates d'examen ; mais garder ce qui dit *quoi* apprendre).

**Garder tout le reste** : explications, raisonnements, exemples et anecdotes utiles, chiffres, exceptions, nuances (« souvent », « sauf », « en théorie »), mises en garde, questions des étudiants avec leur réponse, renvois à d'autres cours, « à retenir », « ça tombe », « pas à apprendre ». Condenser les phrases, pas les informations. En général, le texte fait 40 à 70 % de l'oral.

**Ne rien ajouter** : ni définition, ni complément, ni lien logique que l'enseignant n'a pas fait. Une explication qui manque reste manquante.

Forme :

```
## Nom de la grande partie

{{diapo 12}}

La L-DOPA traverse la barrière hémato-encéphalique, contrairement à la dopamine.

🗣 En pratique, les prises se rapprochent quand l'effet s'épuise avant la dose suivante.

🗣 **À retenir** : c'est le changement de comportement qui doit alerter.
```

- `{{diapo N}}` seul sur sa ligne pour **chaque** diapo du lot, dans l'ordre : le script y met le titre, l'horodatage et l'image. Rien dessous si l'enseignant n'en dit rien.
- `🗣` en début de paragraphe ou de puce : l'information n'est **pas** sur la diapo. Séparer les paragraphes en conséquence. Sans diapo du tout, ne pas mettre de marque.
- Ce qui n'est que sur l'image n'a pas à être recopié ; un mot suffit si le texte serait incompréhensible sans elle.
- `##` : grandes parties données au départ. Reprendre exactement le même titre quand une partie continue d'un lot à l'autre, le script retire le doublon. Pas de `#` ni de `###`.
- Puces ou tableau quand l'enseignant énumère ou compare ; sinon, des phrases.

## 4. Résumer

`NN.resume.md`, tiré du texte rédigé : mêmes titres `##`, puis 3 à 8 puces d'une phrase par partie. Points clés d'abord. Marquer **❗** ce sur quoi l'enseignant insiste, et dire ce qui n'est pas à apprendre. Ne pas y mettre un passage douteux sans son `⚠`.

## 5. Se relire

Reprendre le lot source passage par passage : chaque information est-elle dans le texte ? Puis l'inverse : chaque phrase du texte a-t-elle son passage ? Une négation ou un « sauf » perdu inverse le sens ; les vérifier en premier.
