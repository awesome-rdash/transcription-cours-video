# 3. Exporter le cours

## Faire le PDF, s'il est voulu

L'utilisateur peut aussi le demander plus tard : poser alors la question 8 de `references/questions-de-depart.md`, puis faire `etapes/2c-trancher-les-points.md`.

```
<py> <skill>/scripts/3-exporter-pdf.py <cours> --definitif      # sans --definitif : provisoire s'il reste quelque chose à faire
```

- **`--definitif`**, chaque fois que la personne veut la version finale. Le script refuse alors s'il reste un point à trancher, des retours pas reportés, une écoute prévue et pas finie ou une seconde écoute à faire, et dit lesquels : revenir à `etapes/2c-trancher-les-points.md`.
- **Sans `--definitif`**, un cours qui n'est pas fini donne un PDF « (provisoire) ». Seulement si la personne le demande, en lui disant ce qui reste (`etat.raisons`, dans `pivot.json`). Le PDF définitif le remplacera.
- **« le cours a changé depuis son assemblage »**, dans les deux cas : le script lit `pivot.json` seul, et un lot, une décision, une information ou un retour de la page d'écoute est plus récent. Des retours de la page : lancer `2c-ecouter-cours.py reprendre` et les intégrer (« Intégrer ses retours », `etapes/2c-trancher-les-points.md`). Puis relancer `2b-assembler-pivot.py`. Écouter sans rien écrire n'arrête rien.

Il range le PDF dans le dossier d'export du cours, avec les autres fichiers exportés (`references/formats/dossier-d-export.md`), et affiche ce dossier. L'ancien PDF est remplacé.

Regarder les trois premières pages du PDF (page de garde, fiche technique, notice) et une page avec un encadré. La notice dit comment le document a été fait et ne change pas d'un cours à l'autre. Dans un PDF provisoire, vérifier que la page de garde, la fiche technique et le bas des pages le disent.

**Mot de passe**, avec `"pdf": "protégé"` dans les exports voulus (ou `--proteger`) :

- le script ouvre une fenêtre où l'utilisateur tape lui-même le mot de passe : le prévenir avant de lancer ;
- ne jamais demander, lire ni transmettre ce mot de passe dans la conversation ;
- dire que « Données du cours », « Cours pour les cartes » et les images restent lisibles sans mot de passe, et qu'un mot de passe perdu ne se retrouve pas, mais que le PDF peut être refait.

**Cours rédigé avant la mise en valeur** (ni gras ni encadrés) : si la personne refait son PDF, proposer de l'ajouter dans les `NN.redige.md` et `NN.resume.md` d'après `<regles>/2a-rediger-3-mettre-en-valeur.md`, sans changer un mot, puis relancer `2b-assembler-pivot.py` et `3-exporter-pdf.py`.

**Points tranchés avant l'encadré Écart** : `2b-controler-lots.py controler` les liste sous « source citée sans « ecart_source » ». Proposer à la personne de remplir ce champ et d'ajouter les encadrés, d'après `references/formats/corrections-jsonl.md` et `references/formats/texte-de-travail.md`. Ses décisions ne changent pas.


## Le dossier d'export

```
<py> <skill>/scripts/3-exporter-dossier.py <cours> --definitif      # sans --definitif : comme pour le PDF
```

- Il écrit, à part du dossier de travail, tout ce qui se lit ou se donne à un autre programme : PDF, images, audio, données du cours, fichier des cartes. Noms, types et place : `references/formats/dossier-d-export.md`.
- `3-exporter-pdf.py` l'écrit aussi : après lui, inutile de le relancer. Le relancer après tout nouveau `2b-assembler-pivot.py`, et le PDF aussi : un PDF plus ancien que `pivot.json` est retiré.
- L'audio et la vidéo y sont le même fichier que dans le dossier de travail, sous un autre nom : ils ne prennent pas de place en plus. Ne jamais les modifier.
- « Pas de fichier pour les cartes », avec la raison : le dire à la personne, le reste est fait (`references/formats/cours-pour-les-cartes.md`).
- Sans PDF, rien dans ce dossier ne se lit directement : le dire à la personne, et proposer de le faire.
- « aucun dossier où exporter » : poser les questions de `references/questions-des-exports.md`.

## Livrer ailleurs, si la personne le veut

Une copie, sur une clé, dans un dossier synchronisé ou à l'endroit donné par les réglages (`dossier_final`) :

```
<py> <skill>/scripts/3-exporter-dossier.py <cours> <dossier final> --definitif      # --pdf-seul : seulement le PDF ; --complet : audio et vidéo compris
```

- Le relancer après tout nouvel export. Une copie livrée au même endroit sous un ancien nom est remplacée, une version provisoire par la définitive aussi.
- Il refuse d'écraser ce qui ne vient pas de ce cours : compléter le titre ou le numéro, ou choisir un autre dossier.
- PDF protégé : rappeler que le texte du cours, dans « Données du cours » et « Cours pour les cartes », se lit sans mot de passe, et proposer `--pdf-seul`.

## Plusieurs cours

Avec l'outil Workflow, dix cours assemblés au plus par lancement ; il fait le PDF, le dossier d'export et la livraison :

```
Workflow({scriptPath: "<skill>/workflows/3-exporter-cours.js", args: {"skill": "<skill>", "regles": "<regles>", "py": "<py>", "cours": [
  {"dossier": "<cours>", "final": "<dossier final>", "pdf_seul": false, "definitif": true, "demandes": ""}
]}})
```

`definitif` : `true` pour un cours sans point ni question ; `false` seulement si la personne demande un export provisoire. `final` : seulement si la personne veut une copie ailleurs (`emplacements`, `references/formats/reglages-json.md`). `demandes` : ses mots exacts, déjà reportés dans le texte. Sans l'outil : `references/travailler-sans-workflow.md`.

- `termines` : faire le bilan.
- `a_voir_avec_la_personne` : « à trancher », revenir à `etapes/2c-trancher-les-points.md`, avec la `raison` ; « mot de passe à taper », le PDF puis la livraison, avec elle.
- `echecs`, avec leur `raison` : relancer une fois.

## Supprimer la vidéo

Si l'utilisateur a choisi de ne pas la garder : `1-recuperer-video.py nettoyer <cours>`, puis relancer l'export, qui la retire aussi du dossier d'export. L'audio reste : ne jamais le supprimer. Pour un cours recomposé (`references/repartir-les-cours.md`), la vidéo est dans les dossiers d'origine : lancer `nettoyer` sur chacun d'eux, une fois exportés tous les cours qui en sont tirés. Ces dossiers restent en place, sinon leurs vidéos ne sont plus reconnues comme faites.

## Le bilan

Le dossier de travail, le dossier d'export, la copie livrée, les fichiers, s'ils sont provisoires et pourquoi, la relecture humaine (absente, partielle ou complète), le nombre de corrections, les décisions prises, les doutes maintenus, les points vérifiés dans une source et ceux où rien n'a été trouvé, les sources à approuver (`<regles>/2b-verifier-dans-des-sources.md`), les passages fidèles au cours mais signalés comme discutables (« Résumer », `etapes/2b-mener-la-relecture.md`), ce qui manque ou n'a pas pu être vérifié.

Ces documents contiennent le travail d'un tiers : ne pas les commiter, les publier ni les envoyer sans demande expresse de l'utilisateur et sans rappeler les conditions notées.
