# Préparer un cours

Dire où en est le cours, puis le découper pour la rédaction. Ne rien rédiger.

## Où en est-il

Lire `travail/infos.json` et `travail/transcription.json`, et regarder `travail/lots/`. Premier cas qui convient :

1. `transcription.json` absent, ou son `etat` n'est pas `fini` : `impossible`, « transcription pas terminée ».
2. `travail/ecoute.json` contient des `blocs`, des `notes` ou des `reponses` : `impossible`, « écoute à reprendre d'abord ».
3. `relecture_modele` rempli, `pivot.json` présent : `déjà fini`. Ne toucher à rien.
4. `relecture_modele` rempli, niveau demandé 3, et celui du cours plus bas : `impossible`, « déjà relu sans sources externes ».
5. Un `NN.redige.md` existe : `à faire`, sans relancer le découpage, qui décalerait les textes.
6. Sinon : `à faire`, et lancer `<py> <skill>/scripts/4-decouper-en-lots.py <cours>`. S'il refuse (contenu pas vérifié, vidéo répartie) : `impossible`, avec son message. Ne pas lancer `3-repartir-cours.py` : la répartition se décide avec la personne.

**Le niveau de relecture.** Un niveau est demandé et le cours est `à faire` : l'écrire, avec `<py> <skill>/scripts/0-suivre-cours.py completer <cours>` et `{"niveau": 2}`, par exemple. Dans tous les autres cas, ne pas y toucher.

## Ce qu'il faut rendre, si le cours est à faire

- `niveau` : celui qu'affiche ensuite `<py> <skill>/scripts/0-suivre-cours.py montrer <cours>`.
- `lots` : tous les numéros de `travail/lots/`, « 01 », « 02 »…
- `rediges` : ceux qui ont à la fois `NN.redige.md` et `NN.corrections.jsonl`.
- `relu` : vrai seulement si `relecture_modele` nomme un modèle Opus.
- `resumes` : tous les lots si `resume_modele` est rempli et que chacun a son `NN.resume.md` ; sinon, liste vide.
- `parties` : les grandes parties du cours, d'après les titres de `travail/diapos.json`, une par ligne : `## Titre : diapos 1 à 6`. Chaque diapo est dans une partie et une seule. Sans diapo, d'après `transcription-brute.md`. Si des lots sont déjà rédigés, reprendre leurs titres `##`.
- `termes` : 20 à 60 termes techniques et noms propres, pris dans les diapos et `travail/ressource.md`, séparés par des virgules.
- `trous` : chaque passage de plus de 15 s sans parole reconnue, ou fait de termes qui se suivent sans phrase, avec son début et sa fin (« 12:00-12:40 »). La reconnaissance vocale a pu y perdre du texte. Comparer pour cela le `fin` et le `debut` des lignes de `travail/segments.jsonl` par une commande, sans les lire toutes.

`etat` autre que `à faire` : listes et textes vides, `relu` à faux, `niveau` tel qu'affiché.
