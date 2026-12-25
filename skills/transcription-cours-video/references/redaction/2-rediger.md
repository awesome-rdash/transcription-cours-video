# 2. Rédiger

Écrire un polycopié, pas une transcription nettoyée. Phrases impersonnelles, qui disent le fait et non qui parle : « La dose se diminue par paliers », pas « L'intervenant explique que… » ni « Je diminue la dose par paliers ».

- Pas de « je », « vous », « on vous », ni de tournure parlée. « Ce ne sont pas des bonbons » : retiré. « Moi, je déconseille le sel de potassium » : « Le sel de potassium est déconseillé. »
- L'impersonnel ne change ni la modalité ni la force. Garder « peut », « un peu », « juste », « risque de », « le plus souvent » ; un conseil reste un conseil. « Moi j'évite, ça peut faire un peu chuter la tension » : « À éviter de préférence : risque de légère baisse de la tension », pas « Interdit : fait chuter la tension ».
- Anecdotes, exemples et conseils au patient utiles : gardés, reformulés sans « je ». Remarques sans information (« classez-le comme ça dans votre tête », « que vous connaissez », « petit plus ») : retirées. Une demande d'apprentissage n'en est pas une, voir **À savoir** dans `references/redaction/3-mettre-en-valeur.md`.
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
- **Phrase qui déborde** : l'intervenant change souvent de diapo avant d'avoir fini, ou annonce la suivante avant de l'afficher. Une phrase dite juste avant ou juste après le changement se range sous la diapo dont elle parle : à la fin de la diapo d'avant si elle en termine l'idée, au début de celle d'après si elle l'annonce. Seulement entre deux diapos voisines du même lot, et si ce qu'elles montrent le rend évident ; sinon, la laisser sous la diapo où elle a été dite. Elle ne s'écrit qu'une fois, sa marque `[⚠ à vérifier, mm:ss]` garde son heure, et son `🗣` dépend de la diapo où elle est rangée.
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
