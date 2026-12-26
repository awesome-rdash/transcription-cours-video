# 2c. Trancher, intégrer, contrôler

- Dire combien de points restent, et proposer la page de réécoute (« La personne relit ») pour les trancher.
- **La version définitive**, PDF ou non, ne se fait **qu'une fois chaque doute et chaque écart tranché par la personne qui la génère**, ou noté « doute maintenu » (`<regles>/2c-integrer-les-retours.md`), et ses retours reportés.
- **Elle veut lire avant de trancher** : passer à `etapes/3-exporter-le-cours.md`. Tout ce qui est exporté est alors « provisoire », et le dit : dans les noms, dans les fichiers et sur chaque page du PDF. Chaque point ouvert y a un encadré **Écart** qui finit par « Pas de décision humaine prise. » : l'export l'écrit, jamais un agent dans un lot. Le proposer une fois, sans insister pour l'un ou l'autre.
- **`reecoute_a_faire` à `true`** dans `fiche.json` : faire d'abord la seconde écoute (« Enquêter », `etapes/2b-mener-la-relecture.md`).
- **Niveau 1** : aucune écoute n'est attendue. Aucun point à trancher, aucune correction dite dans la conversation : passer à `etapes/3-exporter-le-cours.md`.
- **Niveau 2 ou 3** : la version définitive attend aussi l'écoute de tout le cours. La personne ne veut finalement répondre qu'aux points : baisser le niveau à 1 (« Changer de niveau », `etapes/2b-mener-la-relecture.md`), seulement si elle le dit.

## La personne relit

Dans une page, qui réunit l'audio, les diapos, le texte à corriger sur place et les points à trancher avec leurs réponses à cliquer. Lancer en tâche de fond, sans limite de durée :

```
<py> <skill>/scripts/2c-ecouter-cours.py ouvrir <cours> --doutes      # seulement les points à trancher
<py> <skill>/scripts/2c-ecouter-cours.py ouvrir <cours>               # tout le cours
```

1. La commande affiche l'adresse de la page. L'ouvrir dans le navigateur de Claude s'il y en a un ; sinon, ou si l'audio n'y marche pas, relancer avec `--navigateur`, qui l'ouvre dans celui de la personne.
2. Lui dire en deux phrases quoi faire, puis de cliquer sur « J'ai fini ». Le résumé n'est pas dans la page : il a été relu par une IA, et elle peut lire les `travail/lots/NN.resume.md` à part si elle le veut. Ne modifier aucun lot pendant ce temps.
3. Attendre la fin de la commande : « J'ai fini » l'arrête. Si elle s'arrête autrement, ou si la personne veut continuer un autre jour, la relancer : tout est gardé dans `travail/ecoute.json`.

L'écoute complète est possible à tout niveau, et plus tard aussi. Ouvrir tout un cours de niveau 1 par cette commande le fait passer au niveau 2 : il est provisoire jusqu'à la fin de l'écoute. Le dire à la personne. Avec `--doutes`, ou depuis la page qui liste les cours, le niveau ne change pas.

**Plus tard, plusieurs cours, ou Claude fermé** : une page qui liste tous les cours, ouverte par un raccourci (`references/ecouter-sans-claude.md`). Le proposer dès qu'il y a plus d'un cours à écouter. Quand la personne dit « reprends les cours écoutés », `workflows/2c-reprendre-cours.js` fait « Intégrer ses retours » et « Contrôler », jusqu'à l'assemblage. L'export est un autre lancement, `workflows/3-exporter-cours.js`, selon ce même fichier.

**Sans page** (pas d'audio, ou elle ne s'ouvre pas) : afficher les points avec `2c-trancher-doutes.py lister <cours>` et les demander tous en une fois dans la conversation, chacun avec sa minute, le lien de la vidéo, ce qui a été entendu, ce que dit la diapo ou la ressource, la source trouvée et les choix possibles.

Claude peut proposer une lecture probable en disant sur quoi elle repose, mais **ne décide jamais à la place de la personne**, même si la réponse paraît évidente.

## Intégrer ses retours

La personne a tranché. Ses retours se reportent dans le texte et le résumé, la même erreur se corrige là où elle revient, et rien d'autre ne change.

1. **Reporter** :

   ```
   <py> <skill>/scripts/2c-ecouter-cours.py reprendre <cours>      # --par "Nom" si realise_par manque ou si une autre personne a écouté
   ```

   Le script reporte les textes et les passages déplacés d'une diapo à une autre dans les `NN.redige.md`, note les réponses, et affiche chaque changement et chaque note laissée pour Claude, qui n'est pas encore dans le texte. Page jamais ouverte : sauter `reprendre`. « CONFLITS, PAS REPORTÉS » : les régler avec la personne, comme le dit le script, avant la suite. Réponses données dans la conversation : les noter toutes ensemble, car les numéros changent après chaque appel.

   ```
   <py> <skill>/scripts/2c-trancher-doutes.py noter <cours> <<'FIN'
   {"1": "confirmé à l'écoute : 5 mg", "2": "garder l'oral et citer la diapo"}
   FIN
   ```

2. **Faire intégrer par Opus** : un seul sous-agent Opus (`model: "opus"`) pour tout le cours, car il cherche la même erreur dans tous les lots. Lui donner :
   - toute la sortie de `reprendre`, et les réponses ou corrections données dans la conversation, résumé compris ;
   - les diapos écoutées (`ecoutees`, dans `travail/ecoute.json`) ;
   - le dossier `travail/lots/`, les images, `sources/ressource.md`, `realise_par`, et si les sources externes sont activées (niveau 3) ;
   - les chemins de `<regles>/2c-integrer-les-retours.md`, qui est sa consigne, de `references/formats/corrections-jsonl.md`, de `references/formats/texte-de-travail.md`, de `<regles>/2a-rediger-1-situer.md`, de `<regles>/2a-rediger-3-mettre-en-valeur.md` et de `<regles>/2b-ecrire-le-resume.md`.

   Il met le texte et le résumé en accord avec chaque retour, sans rien modifier d'autre, et rend la liste de ses modifications et des questions nouvelles. Sans Opus disponible : le faire soi-même, en suivant sa consigne.

## Contrôler

1. **Faire relire les résumés modifiés**, eux seuls, par un sous-agent Opus (`model: "opus"`) qui n'est pas celui d'« Intégrer ses retours ». Mêmes fichiers et même consigne que dans « Résumer », `references/travailler-sans-workflow.md`, plus la liste des retours de la personne : ses mots ne sont pas à corriger. Sans Opus ou sans sous-agent : comme au même endroit.
2. **Contrôler soi-même chaque point modifié** : chaque changement affiché par `reprendre`, chaque modification rendue par les sous-agents. Lire le passage dans `NN.redige.md` et `NN.resume.md` :
   - les mots de la personne sont intacts, et chaque passage qu'elle a déplacé est resté où elle l'a mis, une seule fois ;
   - chaque note pour Claude est suivie, ni plus ni moins, et une précision que l'intervenant n'a pas dite porte « Précision de … » ;
   - chaque décision est reportée dans le texte et dans le résumé, et sa marque `⚠` retirée ;
   - chaque point tranché qui a des `sources` a le bon `ecart_source`, chaque doute maintenu a son encadré, et un encadré `**Écart** :` ne dit rien que la ligne ne dise (`references/formats/corrections-jsonl.md`) ;
   - chaque modification découle d'un retour, ou remet le résumé en accord avec le texte. Sinon, remettre le texte d'avant ;
   - sources externes activées (niveau 3) : chercher les termes techniques qu'elle a changés ou ajoutés, selon `<regles>/2b-verifier-dans-des-sources.md`.
3. **Un écart de fond découvert ici**, par un sous-agent ou par ce contrôle, est une nouvelle ligne `ecart` (`references/formats/corrections-jsonl.md`), donc une nouvelle question : jamais une correction directe, ni une simple note dans le texte. Les `decision` déjà prises ne changent pas. Une faute de rédaction signalée hors des retours ne se corrige pas d'office non plus : la soumettre à la personne.
4. **Relancer** `2b-controler-lots.py controler` et `2b-assembler-pivot.py`.
5. **Des heures « à noter »**, qu'annonce l'assemblage : un paragraphe déplacé ou à peine corrigé garde la sienne, les autres sont à dater. Faire « Dater les paragraphes » (`etapes/2b-mener-la-relecture.md`) avec les lots cités, puis assembler à nouveau. « Jamais notées » : ne rien faire.
6. **Revenir vers la personne** seulement s'il reste un point sans réponse, une question des sous-agents ou une contradiction : tout en une fois, avec `ouvrir --doutes` pour les doutes et les écarts, et dans la conversation pour le reste (variante proposée, mot au sens incertain, faute signalée), puis reprendre à « Intégrer ses retours ». Un point qu'elle a choisi de laisser ouvert ne se redemande pas : l'export reste provisoire.

**Troisième lecture**, seulement si la personne la demande pour un passage qu'elle n'arrive pas à comprendre :

```
<py> <skill>/scripts/2b-reecouter-passages.py <cours> --modele large-v3 --moments "32:34"
```

Si `large-v3` est absent, le script refuse : demander l'accord avant de le télécharger (3,1 Go). S'il échoue ou si la mémoire manque, le dire et en rester là.

`relecture_humaine`, dans `fiche.json`, est remplie par `reprendre` d'après les diapos écoutées : ne jamais l'écrire à la main. Trancher les doutes seulement ne compte pas comme une relecture. Un lot rédigé à nouveau après l'écoute : elle ne vaut plus. Suivre alors `references/reecrire-un-cours.md`.
