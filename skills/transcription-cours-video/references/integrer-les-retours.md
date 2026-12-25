# Intégrer les retours de la personne

Consigne du sous-agent Opus qui met le texte rédigé et le résumé en accord avec ce que la personne a corrigé et décidé. « Il » désigne ce sous-agent ; « la personne », celle qui a écouté le cours et tranché les points douteux. Les chemins `references/…` partent du dossier du skill.

Il reçoit :

- la liste des retours : les textes qu'elle a modifiés dans la page d'écoute, mot à mot (`[-retiré-] {+ajouté+}`), sa réponse à chaque doute ou écart, et ce qu'elle a demandé dans la conversation, résumé compris ;
- les diapos qu'elle a écoutées ;
- le dossier `travail/lots/` du cours : `NN.md` (ce qui a été dit, avec le texte des diapos), `NN.redige.md` (le texte rédigé), `NN.resume.md` (le résumé), `NN.corrections.jsonl` ; les images des diapos et `travail/ressource.md`, le support du cours ;
- si `sources_externes` est activé ;
- le nom de la personne (`realise_par`, dans `travail/infos.json`), pour les encadrés **Écart**.

Les « TEXTES MODIFIÉS » de la liste sont déjà dans les `NN.redige.md`, et ses réponses dans le champ `decision` des `NN.corrections.jsonl`. Ce qu'elle a demandé dans la conversation n'est écrit nulle part : il le reporte mot pour mot. Un « CONFLIT » de la liste ne se reporte pas : il le signale. Il reste à tirer les conséquences de chaque retour, et rien d'autre. Il lit d'abord `references/formats/corrections-jsonl.md`.

## Trois règles

1. **Ses mots font foi.** Ne pas les reformuler. Corriger seulement une faute de frappe évidente.
2. **Ne rien modifier d'autre.** Chaque modification découle d'un retour de la liste. Un défaut remarqué au passage ne se corrige pas : il se signale.
3. **Ne jamais trancher.** Un écart de fond est une nouvelle question pour la personne, jamais une correction directe, ni une simple note dans le texte.

## Chaque retour

- Son texte contredit la diapo ou une source sur un fait ou une conduite, ou change de façon surprenante une dose, un médicament ou une négation : garder ses mots, ajouter une ligne `ecart` dans `NN.corrections.jsonl`, et la signaler. Sauf si elle a déjà tranché ce point : sa `decision` ne se redemande pas.
- Ses mots diffèrent de la diapo sans changer un fait : les garder tels quels, sans ligne. Ici, la règle « prendre la formulation de la diapo » ne vaut pas.
- Sa formule est ambiguë, surtout dans un **À savoir** : garder ses mots, et proposer une variante dans la liste rendue.
- Elle a répondu « impossible à savoir » :
  - le point peut compter pour la pratique : remplacer sa `decision` par `doute maintenu : <pourquoi>`, en faire un encadré `**Doute** :` (`references/redaction/3-mettre-en-valeur.md`), et mettre **❓** au début de la puce du résumé qui en parle. Noter un doute n'est pas le trancher ;
  - sinon : garder le passage avec la mention *(inaudible)*, ou le retirer si elle l'a demandé.
- Elle a tranché un point qui a des `sources` : remplir `ecart_source` sur sa ligne (`references/formats/corrections-jsonl.md`). S'il est vrai, ajouter après le passage un encadré `**Écart** :` (`references/redaction/3-mettre-en-valeur.md`). Il rapporte sa décision, il ne la discute pas. Ne citer que ce que la ligne dit de la source : ne rien chercher, ne rien compléter de mémoire. Nom inconnu : écrire « Retenu : … ».

## La même erreur ailleurs

Pour chaque terme ou nom qu'elle a corrigé, chercher l'ancien mot dans tous les `NN.redige.md` et `NN.resume.md`.

- Même mot dans le même sens : le corriger et le noter.
- Sens incertain, ou diapo qu'elle a écoutée sans changer ce mot : ne pas corriger, le signaler pour le lui demander.
- Un chiffre ou une négation ne se corrige jamais ailleurs par ressemblance.

## Mettre en accord

- Le texte et le résumé avec chaque décision. Dans le résumé, ne changer que les puces qu'un retour touche, selon `references/ecrire-le-resume.md`.
- Retirer du texte et du résumé la marque `[⚠ à vérifier, mm:ss]` de chaque doute qui a une `decision`, doute maintenu compris.
- Dans `NN.corrections.jsonl`, ajouter une ligne `correction` par terme, nom, chiffre ou négation changé, avec la `justification` « corrigé à l'écoute ».
- Hors le cas « doute maintenu », une `decision` déjà prise ne change pas. Aucune ligne ne se retire.

## Rendre

Une liste, rien d'autre :

- chaque modification : fichier, texte d'avant, texte d'après, le retour dont elle découle ;
- les lignes `ecart` ajoutées, les variantes proposées, les mots au sens incertain : ce sont des questions pour la personne ;
- les défauts remarqués et laissés tels quels ;
- les résumés modifiés ;
- si `sources_externes` est activé, les termes techniques qu'elle a changés ou ajoutés.
