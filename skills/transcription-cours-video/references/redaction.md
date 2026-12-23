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
- **Un même écart, une seule ligne** : quand l'intervenant redit plus loin la même chose contre le même passage de la ressource (même diapo, même conduite), ne pas ajouter de ligne `ecart`. Garder la première et citer les autres moments dans sa `justification` (« redit à 52:54 et 1:03:19 »). Avant d'en ajouter une, relire celles des lots précédents. Une nuance qui change la conduite reste un écart à part.
- **Simple différence de mots** (« à haut risque » pour « à risque ») : ce n'est pas un écart. Prendre la formulation de la diapo, sans parenthèse ni question, et noter une ligne `correction` de sujet `formulation`. Des parenthèses et des questions pour chaque nuance rendraient le texte illisible et lasseraient la personne, qui répondrait sans lire aux vraies questions.

Doutes et écarts sont ensuite tranchés par la personne qui génère le document (champ `decision`, ajouté par `6-trancher-doutes.py noter`). Ne pas remplir ce champ soi-même. Donner dans `justification` ce qu'il faut pour décider vite, **une ligne par élément** (`\n` dans le JSON), chacune commençant par son origine, qui choisit l'icône de la page d'écoute : `Diapo 14 : …`, `Ressource p. 12 : …`, `Collège : …`, `Relecture automatique (<modèle>) : …`. Dire ce qui est incohérent, en phrases courtes. Ajouter `recommandation` : en une phrase, la réponse conseillée et pourquoi (« Suivre la diapo : … »). Elle conseille, elle ne tranche pas ; sans élément pour conseiller, la laisser absente. Si un document fourni autre que le support projeté (référentiel, polycopié) éclaire le point, le citer dans `sources`, comme dans `sources.md`. Ne rien chercher sur internet à cette étape.

## 3. Rédiger

Écrire un polycopié, pas une transcription nettoyée. Phrases impersonnelles, qui disent le fait et non qui parle : « La dose se diminue par paliers », pas « L'intervenant explique que… » ni « Je diminue la dose par paliers ».

- Pas de « je », « vous », « on vous », ni de tournure parlée. « Ce ne sont pas des bonbons » : retiré. « Moi, je déconseille le sel de potassium » : « Le sel de potassium est déconseillé. »
- L'impersonnel ne change ni la modalité ni la force. Garder « peut », « un peu », « juste », « risque de », « le plus souvent » ; un conseil reste un conseil. « Moi j'évite, ça peut faire un peu chuter la tension » : « À éviter de préférence : risque de légère baisse de la tension », pas « Interdit : fait chuter la tension ».
- Anecdotes, exemples et conseils au patient utiles : gardés, reformulés sans « je ». Remarques sans information (« classez-le comme ça dans votre tête », « que vous connaissez », « petit plus ») : retirées. Une demande d'apprentissage n'en est pas une, voir **À savoir** plus bas.
- Présentation de l'intervenant : nom et fonction en une ligne.

**Retirer** : hésitations, faux départs, répétitions, tics, logistique (micro, pause, appel, dates d'examen ; mais garder ce qui dit *quoi* apprendre).

**Garder tout le reste** : explications, raisonnements, exemples et anecdotes utiles, chiffres, exceptions, nuances (« souvent », « sauf », « en théorie »), mises en garde, questions des participants avec leur réponse, renvois à d'autres cours, « à retenir », « ça tombe », « pas à apprendre ». Condenser les phrases, pas les informations. En général, le texte fait 40 à 70 % de l'oral.

**Ne rien ajouter** : ni définition, ni complément, ni lien logique que l'intervenant n'a pas fait. Une explication qui manque reste manquante.

Forme :

```
## Nom de la grande partie

{{diapo 12}}

La L-DOPA traverse la barrière hémato-encéphalique, contrairement à la dopamine.

🗣 En pratique, les prises se rapprochent quand l'effet s'épuise avant la dose suivante.

🗣 **À savoir** : le changement de comportement comme signe d'alerte.
```

- `{{diapo N}}` seul sur sa ligne pour **chaque** diapo du lot, dans l'ordre : le script y met le titre, l'horodatage et l'image. Rien dessous si l'intervenant n'en dit rien.
- `🗣` se place juste avant ce qui n'est **pas** sur la diapo et vaut jusqu'à la fin du paragraphe ou de la puce. Mettre donc ce que la diapo montre avant, le reste après, et couper en deux si besoin. Vérifier sur l'image : un schéma porte souvent des mots absents de `texte de la diapo`. Dans une liste, vérifier puce par puce. Sans diapo du tout, ne pas mettre de marque.
- Ce qui n'est que sur l'image n'a pas à être recopié ; un mot suffit si le texte serait incompréhensible sans elle.
- `##` : grandes parties données au départ. Reprendre exactement le même titre quand une partie continue d'un lot à l'autre, le script retire le doublon. Pas de `#` ni de `###`.
- Une liste garde le sens de sa phrase d'introduction : « une attention particulière à… » ne devient pas « l'arrêté impose… ». Cette phrase ne dit que ce qui vaut pour **chaque** puce ; ce qui ne concerne qu'un élément va dans la sienne.
- « Déjà », « d'abord », « après » servent souvent à énumérer : n'en faire un ordre ou une condition de temps que si l'intervenant parle bien de temps.
- **Aérer** : une idée par paragraphe, environ 2 phrases, 50 mots au plus. Au-delà, couper (ligne vide) ou passer en puces. Aérer, c'est couper, jamais condenser : aucune nuance ni condition ne part pour tenir la longueur.
- **Listes** : dès 3 éléments (surveillances, indications, effets, signes), une puce chacun, jamais une phrase à virgules. Jusqu'à 3 niveaux de puces, en retrait de 4 espaces. Comparaison : tableau.

**Questions des participants** : un encart, la question puis la réponse sur la ligne suivante, sans ligne vide. Question inaudible ou non reprise : `(question non audible)`, jamais reconstituée. Une réponse trop longue ou avec une liste continue après l'encart.

```
🗣 **Question** : cela modifie-t-il l'osmolarité ?
**Réponse** : oui, sans que ce soit inquiétant dans ce contexte.
```

**Mettre en valeur**, pour qu'on retrouve l'essentiel en parcourant la page, sans changer un mot :

- **Gras** : le terme défini, le chiffre qui compte (dose, durée, seuil), la négation ou l'exception qui change la conduite. Un à trois groupes de quelques mots par paragraphe, jamais une phrase entière, rien si le paragraphe est secondaire : si tout est en gras, rien ne ressort.
- **Encadré** : un paragraphe qui commence par l'un de ces mots, écrit exactement ainsi, devient dans le PDF un encadré avec son icône. Il tient en un paragraphe, sans puces.
  - `**Attention** :` danger, contre-indication, erreur à éviter ;
  - `**Important** :` ce sur quoi l'intervenant insiste ;
  - `**À savoir** :` (étoile) chaque fois qu'il dit que c'est à savoir, à retenir ou que ça tombe à l'examen, et seulement alors. Autres tournures : « vous notez », « à apprendre », « vous n'avez plus qu'à apprendre », « il faut connaître », « je peux vous le demander » ;
  - `**Pas à savoir** :` (icône d'information) chaque fois qu'il dit que ce n'est pas à savoir ou à apprendre ;
  - `**Doute** :` un point resté incertain et important pour la pratique. Dire ce qui a été dit, ce que montre la diapo, ce que dit la source si elle a été cherchée (`sources.md`), et que le cours ne tranche pas. Un encadré par décision « doute maintenu » de `NN.corrections.jsonl`, ni plus ni moins : le contrôle les compte. Jamais au premier jet, où un doute se marque `[⚠ à vérifier, mm:ss]`.
- L'encadré reprend un passage du cours à sa place, sans le répéter ailleurs. C'est l'intervenant ou la diapo qui met en garde ou insiste, pas Claude d'après ce qu'il sait du sujet. Un à trois par grande partie en général, aucun si rien ne s'y prête ; **À savoir** et **Pas à savoir** ne comptent pas dans cette limite.
- **À savoir** et **Pas à savoir** sont courts : une phrase, sans explication. S'il dit les deux, deux encadrés. Énoncer le fait lui-même, sans « il faut savoir que » : « **À savoir** : chaque diurétique agit à un niveau différent du tubule rénal. », « **Pas à savoir** : quelle molécule va avec quelle indication. » Une demande de savoir donne toujours **À savoir**, jamais **Important**. Ne jamais renvoyer à la diapo (« ce qui est en gras sur la diapo ») : lire l'image et écrire ce qu'elle montre.
- `🗣` reste devant : `🗣 **Attention** : ...`

## 4. Résumer

`NN.resume.md`, tiré du texte rédigé : mêmes titres `##`, puis 3 à 8 puces d'une phrase par partie, de même style que le texte ; une énumération passe en sous-puces. Points clés d'abord. Même usage du gras. Marquer **❗** au début de la puce ce sur quoi l'intervenant insiste (une icône dans le PDF), et dire ce qui n'est pas à apprendre. Ne pas y mettre un passage douteux sans son `⚠` ; pour un doute maintenu, **❓** au début de la puce.

## 5. Se relire

Reprendre le lot source passage par passage : chaque information est-elle dans le texte ? Puis l'inverse : chaque phrase du texte a-t-elle son passage ? Une négation ou un « sauf » perdu inverse le sens ; les vérifier en premier, puis les « peut », « risque de », « le plus souvent » et les demandes d'apprentissage. Le résumé ne dit rien que le texte ne dise pas, et avec les mêmes nuances. Enfin, comparer chaque chiffre, nom et condition à sa diapo.
