# Traiter plusieurs cours

Pour deux cours ou plus, avec l'outil Workflow. Un seul lancement fait, pour chaque cours, `etapes/2a-rediger-les-lots.md` et `etapes/2b-mener-la-relecture.md`, de la rédaction au texte assemblé, et ne revient qu'à la fin. Ses agents ont leurs consignes dans `references/agents-des-workflows/`, à ne pas lire ici. Sans cet outil : `references/travailler-sans-workflow.md`.

## Avant

- Chaque cours est transcrit et réparti (`etapes/2a-repartir-les-videos.md`) : le workflow ne peut rien demander, il rédigerait un cours sous le titre d'un autre. Lui donner les cours recomposés et les vidéos conformes, jamais une vidéo répartie.
- Un cours déjà entamé à la main au-delà de la rédaction se finit à la main.
- **Dix cours au plus par lancement.** Au-delà, en faire plusieurs, l'un après l'autre.
- Le premier lancement d'une longue série porte sur un seul cours. Dire à la personne ce qu'il a consommé et duré, puis demander son accord pour la suite.

## Lancer

```
Workflow({scriptPath: "<skill>/workflows/2-produire-texte-du-cours.js", args: {
  "skill": "<skill>", "regles": "<regles>", "py": "<py>",
  "cours": ["<cours>", "<autre cours>"],
  "niveau": 3,
  "deuxieme_lecture": true
}})
```

- Chemins complets, avec des `/`. `args` est un objet JSON, pas un texte.
- `niveau`, facultatif : le niveau de relecture (`etapes/2b-mener-la-relecture.md`) de tous ces cours. Il s'écrit dans leur fiche et l'emporte sur le leur. Sans lui, chaque cours garde le sien. Ne le donner que si la personne l'a choisi pour tous.
- `deuxieme_lecture` à `false` : Whisper ne doit pas tourner pour l'instant, par exemple si une autre transcription occupe la carte graphique.
- Il tourne en tâche de fond. Ne pas suivre ses agents un par un, et ne modifier aucun de ces cours pendant ce temps.

## Le résultat

- `prets` : cours assemblés, avec `points`, le nombre de points à trancher, et `signaler`, à redire à la personne.
  - `deuxieme_lecture` à « à faire » : le dire. Le cours porte `reecoute_a_faire` et reste provisoire : faire plus tard ce que dit le point 2 d'« Enquêter » (`etapes/2b-mener-la-relecture.md`), avant que la personne n'écoute ce cours.
- `deja_finis` : rien n'a été touché, leur niveau non plus. Le changer : « Changer de niveau », `etapes/2b-mener-la-relecture.md`.
- `echecs`, avec leur `raison` : relancer une fois avec ces seuls cours. Ce qui est déjà fait n'est pas refait. Sauf « contenu pas vérifié » et « vidéo répartie », qui ne se relancent pas : revenir à `etapes/2a-repartir-les-videos.md`. « Déjà relu sans sources externes » : relancer sans `niveau`, puis monter ce cours à 3 à la main. Encore en échec : finir ce cours à la main, en reprenant à l'étape où il en est.
- Coupé dans la même session : relancer avec `resumeFromRunId`. Dans une autre : relancer avec les mêmes cours.

Ensuite, l'écoute de tous ces cours : `references/ecouter-sans-claude.md`.
