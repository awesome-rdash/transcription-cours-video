# 3. Mettre en valeur

**Mettre en valeur**, pour qu'on retrouve l'essentiel en parcourant la page, sans changer un mot :

- **Gras** : le terme défini, le chiffre qui compte (dose, durée, seuil), la négation ou l'exception qui change la conduite. Un à trois groupes de quelques mots par paragraphe, jamais une phrase entière, rien si le paragraphe est secondaire : si tout est en gras, rien ne ressort.
- **Encadré** : un paragraphe qui commence par l'un de ces mots, écrit exactement ainsi, devient dans le PDF un encadré avec son icône. Il tient en un paragraphe, sans puces.
  - `**Attention** :` danger, contre-indication, erreur à éviter ;
  - `**Important** :` ce sur quoi l'intervenant insiste ;
  - `**À savoir** :` (étoile) chaque fois qu'il dit que c'est à savoir, à retenir ou que ça tombe à l'examen, et seulement alors. Autres tournures : « vous notez », « à apprendre », « vous n'avez plus qu'à apprendre », « il faut connaître », « je peux vous le demander » ;
  - `**Pas à savoir** :` (icône d'information) chaque fois qu'il dit que ce n'est pas à savoir ou à apprendre ;
  - `**Doute** :` un point resté incertain et important pour la pratique. Dire ce qui a été dit, ce que montre la diapo, ce que dit la source si elle a été cherchée (`references/sources-externes.md`), et que le cours ne tranche pas. Un encadré par décision « doute maintenu » de `NN.corrections.jsonl`, ni plus ni moins : le contrôle les compte. Jamais au premier jet, où un doute se marque `[⚠ à vérifier, mm:ss]` ;
  - `**Écart** :` un point que la personne a tranché, alors qu'une source dit autre chose sur un fait ou une conduite. Jamais au premier jet : il s'écrit quand on intègre ses décisions. Juste après le passage, sans `🗣`, en 50 mots au plus, trois lignes qui se suivent, sans ligne vide : ce qui a été dit, ce que dit la source (organisme, année, page), ce qui est retenu et par qui. Exemple plus bas. Deux sources : une ligne chacune. Ne pas dire qui a raison. Un encadré par ligne `ecart_source` vraie de `NN.corrections.jsonl`, ni plus ni moins : le contrôle les compte.
- L'encadré reprend un passage du cours à sa place, sans le répéter ailleurs. C'est l'intervenant ou la diapo qui met en garde ou insiste, pas Claude d'après ce qu'il sait du sujet. Un à trois par grande partie en général, aucun si rien ne s'y prête ; **À savoir**, **Pas à savoir**, **Doute** et **Écart** ne comptent pas dans cette limite.
- **À savoir** et **Pas à savoir** sont courts : une phrase, sans explication. S'il dit les deux, deux encadrés. Énoncer le fait lui-même, sans « il faut savoir que » : « **À savoir** : chaque diurétique agit à un niveau différent du tubule rénal. », « **Pas à savoir** : quelle molécule va avec quelle indication. » Une demande de savoir donne toujours **À savoir**, jamais **Important**. Ne jamais renvoyer à la diapo (« ce qui est en gras sur la diapo ») : lire l'image et écrire ce qu'elle montre.
- `🗣` reste devant : `🗣 **Attention** : ...`

Un encadré **Écart** :

```
**Écart** : à l'oral, 5 mg.
HAS, 2023, p. 12 : 10 mg.
Retenu par Camille Exemple : 5 mg, conforme à l'oral.
```
