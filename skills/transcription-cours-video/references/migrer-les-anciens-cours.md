# Migrer les anciens cours

Un script refuse un cours en disant « ancien rangement » ou « migration coupée » : suivre ce fichier. La migration déplace les fichiers de chaque cours vers le rangement actuel (`references/formats/dossier-du-cours.md`). Le dossier du cours ne change ni de place ni de nom.

Avant : aucune transcription, aucune rédaction en cours, page d'écoute fermée. L'outil refuse de démarrer si un script du skill tourne ; il ne voit pas un agent qui rédige.

```
<py> <skill>/scripts/0-migrer-cours.py simuler        # n'écrit rien
<py> <skill>/scripts/0-migrer-cours.py appliquer      # sauvegarde, puis migre
<py> <skill>/scripts/0-migrer-cours.py verifier       # compare à la sauvegarde
```

1. **`simuler`**, et montrer à la personne : le niveau et le périmètre donnés aux cours, les supports pas retrouvés, les cours arrêtés par un conflit, les anciens cours hors du registre. N'appliquer qu'avec son accord.
2. **`appliquer`**. Coupé, le relancer : il reprend où il en était. Un cours en conflit n'est pas touché, les autres se font.
3. **`verifier`** juste après, avant tout autre travail : il signale aussi ce qui a changé depuis. Code 1 si quelque chose manque.

Sans cours nommé, tous ceux du registre. Pour n'en migrer que quelques-uns, ou un cours que le registre ne connaît pas, donner leurs dossiers à la suite de la commande.

- **« plusieurs périmètres »** : demander à la personne celui de ces cours, puis `--perimetre`. Un cours qui a déjà le sien le garde.
- **« retours d'écoute pas reportés »** : les reprendre d'abord, avec la version du skill qui a servi à écouter.
- **Support pas retrouvé** : l'outil ne devine pas. Demander le fichier à la personne, puis le donner à `2-analyser-support.py remplacer` seulement si ses images doivent être refaites ; sinon, le laisser absent.

## Revenir en arrière

`0-migrer-cours.py annuler` remet chaque cours comme avant, même à moitié migré, avec ses dates. Si un cours a changé depuis, il refuse et liste les fichiers. Avec l'accord de la personne, `--malgre-les-changements` : les versions d'avant reviennent, et les versions changées vont dans la sauvegarde. La sauvegarde est dans `~/.transcription-cours-video/migrations/` ; ne pas la supprimer sans demande de la personne.

## Ranger les anciens fichiers produits

`texte-redige.md`, `resume.md`, `corrections.md`, `fiche-technique.json` et `document.pdf` ne servent plus : les exports les remplacent. Une fois les cours exportés, et si la personne le veut, `0-migrer-cours.py nettoyer-anciens-produits` les déplace dans la sauvegarde. Un cours pas encore assemblé garde les siens.
