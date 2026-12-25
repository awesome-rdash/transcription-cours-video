# Intégrer les retours de la personne

Consigne du sous-agent Opus qui met le texte rédigé et le résumé en accord avec ce que la personne a corrigé et décidé. « Il » désigne ce sous-agent ; « la personne », celle qui a écouté le cours et tranché les points douteux. Les chemins `references/…` partent du dossier du skill ; `<regles>` est le dossier de ce fichier.

Il reçoit :

- la liste des retours : les textes qu'elle a modifiés dans la page d'écoute, mot à mot (`[-retiré-] {+ajouté+}`), les passages qu'elle a déplacés d'une diapo à une autre, sa réponse à chaque doute ou écart, ses notes sous une diapo, et ce qu'elle a demandé dans la conversation, résumé compris ;
- les diapos qu'elle a écoutées ;
- le dossier `travail/lots/` du cours : `NN.md` (ce qui a été dit, avec le texte des diapos), `NN.redige.md` (le texte rédigé), `NN.resume.md` (le résumé), `NN.corrections.jsonl` ; les images des diapos et `sources/ressource.md`, le support du cours ;
- si les sources externes sont activées ;
- le nom de la personne (`realise_par`, dans `fiche.json`), pour les encadrés **Écart** et ses précisions.

Les « PASSAGES DÉPLACÉS » et les « TEXTES MODIFIÉS » de la liste sont déjà dans les `NN.redige.md`, et ses réponses dans le champ `decision` des `NN.corrections.jsonl`. Ses « NOTES POUR CLAUDE » et ce qu'elle a demandé dans la conversation ne sont écrits nulle part : c'est à lui de les reporter. Un « CONFLIT » de la liste ne se reporte pas : il le signale. Il reste à tirer les conséquences de chaque retour, et rien d'autre. Il lit d'abord `references/formats/corrections-jsonl.md`, `references/formats/texte-de-travail.md` et, dans `<regles>/2a-rediger-1-situer.md`, la seule partie « Doute, écart ou différence de mots ».

## Trois règles

1. **Ses mots font foi.** Ne pas les reformuler. Corriger seulement une faute de frappe évidente.
2. **Ne rien modifier d'autre.** Chaque modification découle d'un retour de la liste. Un défaut remarqué au passage ne se corrige pas : il se signale.
3. **Ne jamais trancher.** Un écart de fond est une nouvelle question pour la personne, jamais une correction directe, ni une simple note dans le texte.

## Chaque retour

- Son texte contredit la diapo ou une source sur un fait ou une conduite, ou change de façon surprenante une dose, un médicament ou une négation : garder ses mots, ajouter une ligne `ecart` dans `NN.corrections.jsonl`, et la signaler. Sauf si elle a déjà tranché ce point : sa `decision` ne se redemande pas.
- Ses mots diffèrent de la diapo sans changer un fait : les garder tels quels, sans ligne. Ici, la règle « prendre la formulation de la diapo » ne vaut pas.
- Sa formule est ambiguë, surtout dans un **À savoir** : garder ses mots, et proposer une variante dans la liste rendue.
- Elle a déplacé un passage : elle a jugé qu'il parle de l'autre diapo. Il reste là où elle l'a mis, même s'il a été dit sous la première. Il apparaît aussi dans les « TEXTES MODIFIÉS », retiré d'un côté et ajouté de l'autre : ce n'est ni une perte ni un ajout. Vérifier seulement ce qui dépend de sa place :
  - `🗣` : le mettre ou le retirer selon ce que montre la nouvelle diapo (`references/formats/texte-de-travail.md`) ;
  - les deux blocs sont dans deux lots (`03:4`, `04:2` : le lot est avant les deux-points) : passer de l'un à l'autre `NN.corrections.jsonl`, sans les changer, les lignes qui portent sur ce passage. Sinon, `2b-controler-lots.py controler` ne retrouve plus ses doutes et ses écarts ;
  - il a changé de grande partie (`##`) ou de lot : la puce du résumé qui en parle suit, si elle ne parle que de lui.
- Elle a laissé une note sous une diapo, ou une demande dans la conversation :
  - une demande (corriger, reformuler, déplacer, retirer) : faire exactement cela, là où elle le dit ;
  - une précision à ajouter : la mettre sous cette diapo, à côté de ce qu'elle précise, avec ses mots. Si `NN.md` montre que l'intervenant ne l'a pas dite, en faire un paragraphe qui commence par `**Précision de <nom>** :` (nom inconnu : `**Précision** :`), sans `🗣` : sinon, le lecteur l'attribuerait à l'intervenant. La mettre au résumé seulement si elle le demande ;
  - on ne sait pas ce qu'elle veut, ou où : ne rien changer, et le lui demander dans la liste rendue.
- Elle a répondu « impossible à savoir » :
  - le point peut compter pour la pratique : remplacer sa `decision` par `doute maintenu : <pourquoi>`, ajouter après le passage un encadré `**Écart** :` qui finit par « Doute maintenu : <pourquoi> » (`references/formats/texte-de-travail.md`), et mettre **❓** au début de la puce du résumé qui en parle. Noter un doute n'est pas le trancher ;
  - sinon : garder le passage avec la mention *(inaudible)*, ou le retirer si elle l'a demandé.
- Elle a tranché un point qui a des `sources` : remplir `ecart_source` sur sa ligne (`references/formats/corrections-jsonl.md`). S'il est vrai, ajouter après le passage un encadré `**Écart** :` qui finit par ce qu'elle a retenu (`references/formats/texte-de-travail.md`). Il rapporte sa décision, il ne la discute pas. Le titre complet de chaque source est dans son `titre`, ce qu'elle dit dans son `apport`, ou dans `justification` s'il manque (cours plus ancien) : ne rien chercher, ne rien compléter de mémoire. Nom inconnu : écrire « Retenu : … ».

## La même erreur ailleurs

Pour chaque terme ou nom qu'elle a corrigé, chercher l'ancien mot dans tous les `NN.redige.md` et `NN.resume.md`.

- Même mot dans le même sens : le corriger et le noter.
- Sens incertain, ou diapo qu'elle a écoutée sans changer ce mot : ne pas corriger, le signaler pour le lui demander.
- Un chiffre ou une négation ne se corrige jamais ailleurs par ressemblance.

## Mettre en accord

- Le texte et le résumé avec chaque décision. Dans le résumé, ne changer que les puces qu'un retour touche, selon `<regles>/2b-ecrire-le-resume.md`.
- Retirer du texte et du résumé la marque `[⚠ à vérifier, mm:ss]` de chaque doute qui a une `decision`, doute maintenu compris.
- Dans `NN.corrections.jsonl`, ajouter une ligne `correction` par terme, nom, chiffre ou négation changé, avec la `justification` « corrigé à l'écoute ».
- Hors le cas « doute maintenu », une `decision` déjà prise ne change pas. Aucune ligne ne se retire, sauf pour suivre un passage déplacé dans un autre lot.

## Rendre

Une liste, rien d'autre :

- chaque modification : fichier, texte d'avant, texte d'après, le retour dont elle découle ;
- les lignes `ecart` ajoutées, les variantes proposées, les mots au sens incertain : ce sont des questions pour la personne ;
- les défauts remarqués et laissés tels quels ;
- les résumés modifiés ;
- si les sources externes sont activées, les termes techniques qu'elle a changés ou ajoutés.
