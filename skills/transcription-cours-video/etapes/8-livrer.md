# 8. Exporter, livrer et faire le bilan

## Le dossier d'export

```
<py> <skill>/scripts/3-exporter-dossier.py <cours> --definitif      # sans --definitif : comme à l'étape 7
```

- Il écrit, à part du dossier de travail, tout ce qui se lit ou se donne à un autre programme : texte, résumé, corrections, images, audio, données du cours. Noms, types et place : `references/formats/dossier-d-export.md`.
- `7-creer-pdf.py` l'écrit aussi : après lui, inutile de le relancer. Le relancer après tout nouvel `assembler`, et le PDF aussi : un PDF plus ancien que `pivot.json` est retiré.
- L'audio et la vidéo y sont le même fichier que dans le dossier de travail, sous un autre nom : ils ne prennent pas de place en plus. Ne jamais les modifier.
- « aucun dossier où exporter » : poser les questions de `references/questions-des-exports.md`.

## Livrer ailleurs, si la personne le veut

Une copie, sur une clé, dans un dossier synchronisé ou à l'endroit donné par les réglages (`dossier_final`) :

```
<py> <skill>/scripts/3-exporter-dossier.py <cours> <dossier final> --definitif      # --pdf-seul : seulement le PDF ; --complet : audio et vidéo compris
```

- Le relancer après tout nouvel export. Une copie livrée au même endroit sous un ancien nom est remplacée, une version provisoire par la définitive aussi.
- Il refuse d'écraser ce qui ne vient pas de ce cours : compléter le titre ou le numéro, ou choisir un autre dossier.
- PDF protégé : rappeler que le texte rédigé et le résumé copiés à côté se lisent sans mot de passe, et proposer `--pdf-seul`.

## Plusieurs cours

Avec l'outil Workflow, dix cours assemblés au plus par lancement ; il fait les étapes 7 et 8 :

```
Workflow({scriptPath: "<skill>/workflows/3-exporter-cours.js", args: {"skill": "<skill>", "regles": "<regles>", "py": "<py>", "cours": [
  {"dossier": "<cours>", "final": "<dossier final>", "pdf_seul": false, "definitif": true, "demandes": ""}
]}})
```

`definitif` : `true` pour un cours sans point ni question ; `false` seulement si la personne demande un export provisoire. `final` : seulement si la personne veut une copie ailleurs (`emplacements`, `references/formats/reglages-json.md`). `demandes` : ses mots exacts, déjà reportés dans le texte. Sans l'outil : `references/travailler-sans-workflow.md`.

- `termines` : faire le bilan.
- `a_voir_avec_la_personne` : « à trancher », revenir à `etapes/6-trancher.md`, avec la `raison` ; « mot de passe à taper », étape 7 puis livraison, avec elle.
- `echecs`, avec leur `raison` : relancer une fois.

## Supprimer la vidéo

Si l'utilisateur a choisi de ne pas la garder : `1-recuperer-video.py nettoyer <cours>`, puis relancer l'export, qui la retire aussi du dossier d'export. L'audio reste : ne jamais le supprimer. Pour un cours recomposé (`references/repartir-les-cours.md`), la vidéo est dans les dossiers d'origine : lancer `nettoyer` sur chacun d'eux, une fois exportés tous les cours qui en sont tirés. Ces dossiers restent en place, sinon leurs vidéos ne sont plus reconnues comme faites.

## Le bilan

Le dossier de travail, le dossier d'export, la copie livrée, les fichiers, s'ils sont provisoires et pourquoi, la relecture humaine (absente, partielle ou complète), le nombre de corrections, les décisions prises, les doutes maintenus, les points vérifiés dans une source et ceux où rien n'a été trouvé, les sources à approuver (`<regles>/2b-verifier-dans-des-sources.md`), les passages fidèles au cours mais signalés comme discutables (5c, `etapes/5-relire.md`), ce qui manque ou n'a pas pu être vérifié.

Ces documents contiennent le travail d'un tiers : ne pas les commiter, les publier ni les envoyer sans demande expresse de l'utilisateur et sans rappeler les conditions notées.
