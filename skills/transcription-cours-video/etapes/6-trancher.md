# 6. Trancher et intégrer

- **Sans PDF** : dire combien de points restent et proposer la page de réécoute (6a) pour les trancher, sans l'exiger. Les points laissés ouverts gardent leur marque `⚠` dans le texte.
- **Avec PDF** : c'est la version finale, elle ne se fait **qu'une fois chaque doute et chaque écart tranché par la personne qui la génère**, ou noté « doute maintenu » (6b). Le script la refuse sinon.
- Aucun point à trancher et pas d'écoute voulue : passer à l'étape 7.

## 6a. La personne relit

Dans une page, qui réunit l'audio, les diapos, le texte à corriger sur place et les points à trancher avec leurs réponses à cliquer. Lancer en tâche de fond, sans limite de durée :

```
<py> <skill>/scripts/6-ecouter-et-corriger.py ouvrir <cours> --doutes      # seulement les points à trancher
<py> <skill>/scripts/6-ecouter-et-corriger.py ouvrir <cours>               # tout le cours, si ecoute_humaine
```

1. La commande affiche l'adresse de la page. L'ouvrir dans le navigateur de Claude s'il y en a un ; sinon, ou si l'audio n'y marche pas, relancer avec `--navigateur`, qui l'ouvre dans celui de la personne.
2. Lui dire en deux phrases quoi faire, puis de cliquer sur « J'ai fini ». Ne modifier aucun lot pendant ce temps.
3. Attendre la fin de la commande : « J'ai fini » l'arrête. Si elle s'arrête autrement, ou si la personne veut continuer un autre jour, la relancer : tout est gardé dans `travail/ecoute.json`.

L'écoute complète est possible aussi plus tard, sur un cours déjà rédigé.

**Sans page** (pas d'audio, ou elle ne s'ouvre pas) : afficher les points avec `6-trancher-doutes.py lister <cours>` et les demander tous en une fois dans la conversation, chacun avec sa minute, le lien de la vidéo, ce qui a été entendu, ce que dit la diapo ou la ressource, la source trouvée et les choix possibles.

Claude peut proposer une lecture probable en disant sur quoi elle repose, mais **ne décide jamais à la place de la personne**, même si la réponse paraît évidente.

## 6b. Intégrer ses retours

Une seule passe, dans cet ordre :

1. **Reporter** :

   ```
   <py> <skill>/scripts/6-ecouter-et-corriger.py reprendre <cours>      # --par "Nom" si realise_par manque ou si une autre personne a écouté
   ```

   Le script reporte les textes dans les `NN.redige.md`, note les réponses et affiche chaque changement. Réponses données dans la conversation : les noter toutes ensemble, car les numéros changent après chaque appel.

   ```
   <py> <skill>/scripts/6-trancher-doutes.py noter <cours> <<'FIN'
   {"1": "confirmé à l'écoute : 5 mg", "2": "garder l'oral et citer la diapo"}
   FIN
   ```

2. **Examiner chaque changement et chaque réponse** :
   - le texte de la personne fait foi : ne pas le reformuler. Corriger seulement une faute de frappe évidente ;
   - il contredit la diapo ou une source, ou change de façon surprenante une dose, un médicament ou une négation : garder ses mots, noter l'écart, et le lui demander au point 7 ;
   - sa formule est ambiguë, surtout dans un **À savoir** : garder ses mots, et lui proposer une variante au point 7 ;
   - `sources_externes` activé : chercher les termes techniques qu'elle a changés ou ajoutés, selon `references/sources-externes.md` ;
   - « impossible à savoir » : si le point peut compter pour la pratique, remplacer sa `decision` par `doute maintenu : <pourquoi>` et en faire un encadré `**Doute** :` (`references/redaction/3-mettre-en-valeur.md` ; son signe dans le résumé : `references/redaction/4-resumer.md`) ; sinon, garder le passage avec la mention *(inaudible)*, ou le retirer si elle le souhaite. Claude peut noter lui-même un doute maintenu après avoir présenté le point : signaler un doute n'est pas le trancher.
3. **Chercher la même erreur ailleurs** : pour chaque terme ou nom corrigé, chercher l'ancien mot dans tous les `NN.redige.md` et `NN.resume.md`. Même mot dans le même sens : le corriger et le noter. Sens incertain, ou passage que la personne a écouté sans le changer : le lui demander au point 7. Un chiffre ou une négation ne se corrige jamais ailleurs par ressemblance.
4. **Mettre tout en accord** : texte et résumé avec chaque décision, marques `⚠` tranchées retirées, et dans `NN.corrections.jsonl` une ligne par terme, nom, chiffre ou négation changé (`justification` : « corrigé à l'écoute » ; format de la ligne : `references/formats/corrections-jsonl.md`).
5. **Faire relire par Opus les lots modifiés**, eux seuls, avec la consigne de l'étape 5a (`etapes/5-relire.md` dit quels fichiers lui donner) et la liste des changements : le résumé suit-il le texte, chaque décision est-elle bien reportée ? Les mots de la personne ne sont pas à corriger. Un écart découvert ici est une nouvelle ligne `ecart`, donc une nouvelle question au point 7, jamais une simple note dans le texte ; les `decision` déjà prises ne changent pas.
6. **Relancer** `controler` et `assembler`.
7. **Revenir vers la personne** seulement s'il reste un point sans réponse ou une contradiction : tout en une fois, avec `ouvrir --doutes`, puis reprendre au point 1.

**Troisième lecture**, seulement si la personne la demande pour un passage qu'elle n'arrive pas à comprendre :

```
<py> <skill>/scripts/3-transcrire-audio.py relire <cours> --modele large-v3 --moments "32:34"
```

Si `large-v3` est absent, le script refuse : demander l'accord avant de le télécharger (3,1 Go). S'il échoue ou si la mémoire manque, le dire et en rester là.

`relecture_humaine`, dans `infos.json`, est remplie par `reprendre` d'après les diapos écoutées : ne jamais l'écrire à la main. Trancher les doutes seulement ne compte pas comme une relecture. Un lot rédigé à nouveau après l'écoute : elle ne vaut plus. Suivre alors `references/reecrire-un-cours.md`.
