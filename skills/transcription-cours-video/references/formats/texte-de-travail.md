# Texte de travail : `NN.redige.md`

Dans `travail/lots/`, un fichier par lot. Les scripts et la page d'écoute lisent ces marques.

## Marques

- `{{diapo N}}` seul sur sa ligne pour **chaque** diapo du lot, dans l'ordre : le script y met le titre, l'horodatage et l'image. Rien dessous si l'intervenant n'en dit rien.
- `##` : grandes parties données au départ. Reprendre exactement le même titre quand une partie continue d'un lot à l'autre, le script retire le doublon. Pas de `#` ni de `###`.
- `🗣` se place juste avant ce qui n'est **pas** sur la diapo et vaut jusqu'à la fin du paragraphe ou de la puce. Mettre donc ce que la diapo montre avant, le reste après, et couper en deux si besoin. Vérifier sur l'image : un schéma porte souvent des mots absents de `texte de la diapo`. Dans une liste, vérifier puce par puce. Sans diapo du tout, ne pas mettre de marque.
- `[⚠ à vérifier, mm:ss]` (`h:mm:ss` après une heure, comme dans le lot) : juste après les mots d'un doute (`<regles>/2a-rediger-1-situer.md`). Le même moment va dans `t`, dans `NN.corrections.jsonl` : le contrôle compare les deux.

## Encadrés

Un paragraphe qui commence par l'un des mots prévus, écrit exactement ainsi, devient dans le PDF un encadré avec son icône. Il tient en un paragraphe, sans puces.

Aux mots de `<regles>/2a-rediger-3-mettre-en-valeur.md` s'ajoute `**Écart** :`, sans `🗣`. Il compare, pour un point que la personne a vu, ce qui a été entendu à ce que disent la diapo et les sources. **Jamais au premier jet**, où un doute se marque `[⚠ à vérifier, mm:ss]` : il s'écrit quand on intègre ses décisions, juste après le passage. Des lignes qui se suivent, sans ligne vide, 50 mots au plus sans compter les titres :

1. ce qui a été entendu : « à l'oral : », ou « mal entendu : » si le doute est maintenu ;
2. une ligne pour la diapo, si elle dit autre chose, puis une par source : son **titre complet**, copié du champ `titre`, sa page, ce qu'elle dit. « HAS, 2023 » ne suffit pas : cet organisme publie beaucoup de documents la même année ;
3. la fin, l'une des deux :
   - ce qui est retenu et par qui, si le point est tranché et qu'une source change un fait ou une conduite ;
   - « Doute maintenu : » et la raison, si le point est resté incertain et compte pour la pratique.

Sur chaque ligne, la **valeur qui diffère en gras** : dose, durée, seuil, terme ou négation, quelques mots, jamais la phrase entière. Ne pas dire qui a raison.

```
**Écart** : à l'oral : **5 mg**.
HAS, Titre complet de la recommandation, 2023, p. 12 : **10 mg**.
Retenu par Camille Exemple : **5 mg**, conforme à l'oral.
```

```
**Écart** : mal entendu : **antagoniste partiel**.
Diapo 14 : **agoniste partiel**.
Doute maintenu : le passage est inaudible.
```

Le contrôle les compte d'après `NN.corrections.jsonl`, ni plus ni moins : un encadré « Doute maintenu : » par décision « doute maintenu », un encadré de l'autre sorte par ligne `ecart_source` vraie. « Pas de décision humaine prise. » ne s'écrit jamais dans un lot : c'est la fin de l'encadré qu'un export provisoire ajoute seul pour chaque point ouvert.
