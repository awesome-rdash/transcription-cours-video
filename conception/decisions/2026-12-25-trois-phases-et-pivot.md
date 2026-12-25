# Trois phases, séparées par deux contrats (25 décembre 2026)

Version 0.12.0. Complète `2026-12-23-un-fichier-un-sujet.md`, dont elle change un point : les scripts sont renommés.

## Pourquoi

Les étapes se lisaient les unes les autres : l'extraction des diapos ouvrait les lots, le PDF et le site ouvraient le dossier de travail. Ajouter un export ou une source obligeait à toucher plusieurs étapes, et rien dans un nom de fichier ne disait à quel moment il sert.

## Ce qui a été décidé

- **Trois phases** : 1, récupérer ; 2, transcrire et rédiger (2a), relire (2b), écouter (2c) ; 3, exporter. La phase 0 prépare. Les diapos sont dans la 1, la répartition des vidéos dans la 2a.
- **Deux contrats.** `sources/` entre la 1 et la 2, `pivot.json` entre la 2 et la 3. Une phase ne lit que le contrat d'avant elle. Ajouter une source ne touche donc que la 1, et un export que la 3, à deux détails près de la phase 0 : l'identifiant d'une vidéo, une bibliothèque à installer.
- **Le pivot est du JSON, avec un numéro de format.** Il contient tout ce qu'un export affiche d'un cours, et rien de privé. L'avertissement sur les droits et le lien de don viennent de `credits.json`. Une clé ajoutée ne change pas le numéro ; une clé renommée ou retirée, si.
- **Le pivot existe dès la fin de la 2b**, pour pouvoir exporter une version provisoire (`2026-12-25-export-provisoire.md`). La 2c le refait.
- **Le numéro de la phase est dans le nom** des scripts, étapes, workflows et consignes, et chaque nom se comprend hors de son dossier. Deux étapes peuvent avoir le même numéro : c'est la phase, pas le rang. Leur ordre est celui du tableau de `SKILL.md`.
- **Un script, un verbe** : `5-controler-et-assembler.py` et `3-transcrire-audio.py` sont coupés en deux. Les anciens noms n'ont pas d'alias.
- **Ce qui sert à plusieurs phases** est dans six paquets, chacun au nom de son sujet. En ajouter un demande de changer le test, donc une décision.
- **Deux tests gardent tout cela**, `tests/test_frontieres.py` et `tests/test_depot.py`. Une règle de rangement qu'aucun test ne vérifie ne tient pas.

## Ce qui a été écarté

- Un pivot en Markdown : les exports auraient dû le relire pour y retrouver les points, les sources et les temps.
- Des greffons, un registre d'exports ou de sources : un seul export et peu de sources aujourd'hui. Un fichier de plus au bon endroit suffit.
- Construire maintenant Word, EPUB ou une nouvelle plateforme : seule leur place est prévue (`conception/recettes/`).

## Ce qui change ailleurs

- Le site importait des modules du skill. Il doit lire le dossier d'export, et n'exécuter aucun fichier du skill.
- Le raccourci du Bureau vers la liste des cours est à reposer une fois.
- Les anciens cours sont à migrer (`2026-12-25-rangement-et-migration-des-cours.md`).
- Les décisions plus anciennes citent les anciens noms : la correspondance est dans `conception/plans/2026-12-25-refactor-trois-phases.md`, section 3.3.

## Ce qui reste ouvert

- Un cours seul passe-t-il par les mêmes workflows que plusieurs ? Attend une mesure des tokens et de la durée. D'ici là, `references/plusieurs-cours.md` et la voie étape par étape restent.
- Pas essayés avec de vrais agents depuis le renommage : les workflows, sauf celui des titres de diapos. Pas de transcription réelle de bout en bout non plus.
