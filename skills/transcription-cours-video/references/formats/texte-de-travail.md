# Texte de travail : `NN.redige.md`

Dans `travail/lots/`, un fichier par lot. Les scripts et la page d'écoute lisent ces marques.

## Marques

- `{{diapo N}}` seul sur sa ligne pour **chaque** diapo du lot, dans l'ordre : le script y met le titre, l'horodatage et l'image. Rien dessous si l'intervenant n'en dit rien.
- `##` : grandes parties données au départ. Reprendre exactement le même titre quand une partie continue d'un lot à l'autre, le script retire le doublon. Pas de `#` ni de `###`.
- `🗣` se place juste avant ce qui n'est **pas** sur la diapo et vaut jusqu'à la fin du paragraphe ou de la puce. Mettre donc ce que la diapo montre avant, le reste après, et couper en deux si besoin. Vérifier sur l'image : un schéma porte souvent des mots absents de `texte de la diapo`. Dans une liste, vérifier puce par puce. Sans diapo du tout, ne pas mettre de marque.
- `[⚠ à vérifier, mm:ss]` (`h:mm:ss` après une heure, comme dans le lot) : juste après les mots d'un doute (`<regles>/2a-rediger-1-situer.md`). Le même moment va dans `t`, dans `NN.corrections.jsonl` : le contrôle compare les deux.

## Encadrés

Un paragraphe qui commence par l'un des mots prévus, écrit exactement ainsi, devient dans le PDF un encadré avec son icône. Il tient en un paragraphe, sans puces.

Aux mots de `<regles>/2a-rediger-3-mettre-en-valeur.md` s'ajoutent ces deux-ci :

- `**Doute** :` un point resté incertain et important pour la pratique. Dire ce qui a été dit, ce que montre la diapo, ce que dit la source si elle a été cherchée (`<regles>/2b-verifier-dans-des-sources.md`), et que le cours ne tranche pas. Un encadré par décision « doute maintenu » de `NN.corrections.jsonl`, ni plus ni moins : le contrôle les compte. Jamais au premier jet, où un doute se marque `[⚠ à vérifier, mm:ss]` ;
- `**Écart** :` un point que la personne a tranché, alors qu'une source dit autre chose sur un fait ou une conduite. Jamais au premier jet : il s'écrit quand on intègre ses décisions. Juste après le passage, sans `🗣`, en 50 mots au plus, trois lignes qui se suivent, sans ligne vide : ce qui a été dit, ce que dit la source (organisme, année, page), ce qui est retenu et par qui. Exemple plus bas. Deux sources : une ligne chacune. Ne pas dire qui a raison. Un encadré par ligne `ecart_source` vraie de `NN.corrections.jsonl`, ni plus ni moins : le contrôle les compte.

Un encadré **Écart** :

```
**Écart** : à l'oral, 5 mg.
HAS, 2023, p. 12 : 10 mg.
Retenu par Camille Exemple : 5 mg, conforme à l'oral.
```
