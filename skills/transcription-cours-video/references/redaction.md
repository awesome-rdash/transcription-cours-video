# Corriger et rédiger un lot

Entrée : `travail/lots/NN.md`. Sorties, dans le même dossier : `NN.redige.md`, `NN.resume.md`, `NN.corrections.jsonl` (vide si rien à signaler). Ne pas écrire d'en-tête : le script l'ajoute.

## 1. Situer

Pour chaque diapo du lot, savoir ce qu'elle affiche : lire `texte de la diapo` s'il est là, sinon regarder l'image. Chercher dans `travail/ressource.md` les pages correspondantes (la ligne `support` du lot donne la page ; sinon recherche par mots, sans tout lire).

## 2. Corriger la reconnaissance vocale

Le modèle écrit ce qui sonne pareil : « syndrome de l'aïeul » pour « syndrome de Lyell ». Corriger seulement si l'erreur est **évidente** : le son correspond, et la diapo, la ressource ou la phrase elle-même confirme.

Écrire une ligne dans `NN.corrections.jsonl` pour chaque correction qui touche un terme technique, un nom, un chiffre ou une négation. Les fautes d'accord et la ponctuation se corrigent sans le noter.

```
{"t": 6585, "type": "correction", "sujet": "terme", "origine": "syndrome de l'aïeul", "correction": "syndrome de Lyell", "justification": "diapo 112"}
{"t": 5056, "type": "doute", "sujet": "terme", "origine": "antagoniste partiel", "correction": "", "justification": "la diapo dit « agoniste partiel », l'audio ne permet pas de trancher"}
{"t": 3871, "type": "ecart", "sujet": "terme", "origine": "acide folinique", "correction": "gardé", "justification": "la ressource p. 12 dit « acide folique »"}
```

`t` en secondes (6585 pour 1:49:45). `sujet` : `terme`, `nom`, `chiffre`, `négation`, `formulation` ou `autre`.

- **`doute`** : on ne sait pas ce qui a été dit. Garder les mots entendus et mettre juste après, dans le texte rédigé, `[⚠ à vérifier, mm:ss]` (`h:mm:ss` après une heure, comme dans le lot). Le même moment va dans `t` : le contrôle compare les deux. Ne jamais deviner un chiffre, une dose ou un nom, même quand la bonne valeur semble connue.
- **`ecart`** : on sait ce qui a été dit, mais la ressource ou la diapo **contredit un fait ou une conduite** : chiffre, dose, nom, négation, condition, chose à faire. Garder les mots de l'intervenant et signaler l'écart. L'aligner en silence cacherait une information utile.
- **Simple différence de mots** (« à haut risque » pour « à risque ») : ce n'est pas un écart. Prendre la formulation de la diapo, sans parenthèse ni question, et noter une ligne `correction` de sujet `formulation`. Des parenthèses et des questions pour chaque nuance rendraient le texte illisible et lasseraient la personne, qui répondrait sans lire aux vraies questions.

Doutes et écarts sont ensuite tranchés par la personne qui génère le document (champ `decision`, ajouté par `6-trancher-doutes.py noter`). Ne pas remplir ce champ soi-même. Donner dans `justification` ce qu'il faut pour décider vite : ce que montre la diapo, la page de la ressource. Si un document fourni autre que le support projeté (référentiel, polycopié) éclaire le point, le citer dans `sources`, comme dans `sources.md`. Ne rien chercher sur internet à cette étape.

## 3. Rédiger

Remettre l'oral en texte clair, à la place de l'intervenant et non à propos de lui : « La dose se diminue par paliers », pas « L'intervenant explique que… ».

**Retirer** : hésitations, faux départs, répétitions, tics, logistique (micro, pause, appel, dates d'examen ; mais garder ce qui dit *quoi* apprendre).

**Garder tout le reste** : explications, raisonnements, exemples et anecdotes utiles, chiffres, exceptions, nuances (« souvent », « sauf », « en théorie »), mises en garde, questions des participants avec leur réponse, renvois à d'autres cours, « à retenir », « ça tombe », « pas à apprendre ». Condenser les phrases, pas les informations. En général, le texte fait 40 à 70 % de l'oral.

**Ne rien ajouter** : ni définition, ni complément, ni lien logique que l'intervenant n'a pas fait. Une explication qui manque reste manquante.

Forme :

```
## Nom de la grande partie

{{diapo 12}}

La L-DOPA traverse la barrière hémato-encéphalique, contrairement à la dopamine.

🗣 En pratique, les prises se rapprochent quand l'effet s'épuise avant la dose suivante.

🗣 **À retenir** : c'est le changement de comportement qui doit alerter.
```

- `{{diapo N}}` seul sur sa ligne pour **chaque** diapo du lot, dans l'ordre : le script y met le titre, l'horodatage et l'image. Rien dessous si l'intervenant n'en dit rien.
- `🗣` se place juste avant ce qui n'est **pas** sur la diapo et vaut jusqu'à la fin du paragraphe ou de la puce. Mettre donc ce que la diapo montre avant, le reste après, et couper en deux si besoin. Vérifier sur l'image : un schéma porte souvent des mots absents de `texte de la diapo`. Sans diapo du tout, ne pas mettre de marque.
- Ce qui n'est que sur l'image n'a pas à être recopié ; un mot suffit si le texte serait incompréhensible sans elle.
- `##` : grandes parties données au départ. Reprendre exactement le même titre quand une partie continue d'un lot à l'autre, le script retire le doublon. Pas de `#` ni de `###`.
- Une liste garde le sens de sa phrase d'introduction : « une attention particulière à… » ne devient pas « l'arrêté impose… ».
- Puces ou tableau quand l'intervenant énumère ou compare ; sinon, des phrases.

**Mettre en valeur**, pour qu'on retrouve l'essentiel en parcourant la page, sans changer un mot :

- **Gras** : le terme défini, le chiffre qui compte (dose, durée, seuil), la négation ou l'exception qui change la conduite. Un à trois groupes de quelques mots par paragraphe, jamais une phrase entière, rien si le paragraphe est secondaire : si tout est en gras, rien ne ressort.
- **Encadré** : un paragraphe qui commence par l'un de ces mots, écrit exactement ainsi, devient dans le PDF un encadré avec son icône. Il tient en un paragraphe, sans puces.
  - `**Attention** :` danger, contre-indication, erreur à éviter ;
  - `**Important** :` ce sur quoi l'intervenant insiste ;
  - `**À retenir** :` seulement s'il dit de le retenir ou que ça tombe à l'examen ;
  - `**Doute** :` un point resté incertain et important pour la pratique. Dire ce qui a été dit, ce que montre la diapo, ce que dit la source si elle a été cherchée (`sources.md`), et que le cours ne tranche pas. Un encadré par décision « doute maintenu » de `NN.corrections.jsonl`, ni plus ni moins : le contrôle les compte. Jamais au premier jet, où un doute se marque `[⚠ à vérifier, mm:ss]`.
- L'encadré reprend un passage du cours à sa place, sans le répéter ailleurs. C'est l'intervenant ou la diapo qui met en garde ou insiste, pas Claude d'après ce qu'il sait du sujet. Un à trois par grande partie en général, aucun si rien ne s'y prête.
- `🗣` reste devant : `🗣 **Attention** : ...`

## 4. Résumer

`NN.resume.md`, tiré du texte rédigé : mêmes titres `##`, puis 3 à 8 puces d'une phrase par partie. Points clés d'abord. Même usage du gras. Marquer **❗** au début de la puce ce sur quoi l'intervenant insiste (une icône dans le PDF), et dire ce qui n'est pas à apprendre. Ne pas y mettre un passage douteux sans son `⚠` ; pour un doute maintenu, **❓** au début de la puce.

## 5. Se relire

Reprendre le lot source passage par passage : chaque information est-elle dans le texte ? Puis l'inverse : chaque phrase du texte a-t-elle son passage ? Une négation ou un « sauf » perdu inverse le sens ; les vérifier en premier. Enfin, comparer chaque chiffre, nom et condition à sa diapo.
