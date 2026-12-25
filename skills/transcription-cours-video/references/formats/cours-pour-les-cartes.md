# « Cours pour les cartes »

Le texte rédigé d'un cours, rangé par page du support, pour un générateur de cartes qui a ce support sous les yeux. Fait de `pivot.json` à chaque export (`references/formats/dossier-d-export.md`) : ne jamais le corriger à la main. Il se copie tel quel.

```
Cours : Santé des femmes. Texte rédigé de l'oral, version provisoire. Vidéo du 2025-11-05, Dr Prénom Nom.
Pages : rang de la page dans « Support - Santé des femmes.pdf » (38 pages), pas le numéro imprimé. Minutes : début de la diapo dans la vidéo.
🗣 : la suite du paragraphe ou de la puce n'est dite qu'à l'oral. Sans 🗣 : aussi sur la diapo.
[NON TRANCHÉ] : deux versions s'opposent, ou l'écoute est incertaine. Le fait visé va au rapport ; aucune des versions n'entre dans l'inventaire ni dans une carte. Le reste de la diapo sert normalement.
« Page non sûre. » : le texte est rangé avec la diapo d'avant ; citer la minute, pas la page.

## p. 9 — 2. Mortalité

### Diapo 9 (14:12) : Première cause de décès
Page non sûre.
Exemple inventé : 18 millions de décès, 🗣 surtout après 65 ans.

[NON TRANCHÉ] Chiffre (14:20). Entendu : « 18 millions ». Diapo 9 : « 18,9 millions ».

## p. 9 — 3. Cancer

### Diapo 9 (14:12) : Première cause de décès (suite)
Page non sûre.
🗣 Exemple inventé, la partie 3 s'ouvre sans changer de diapo.
```

## Les lignes

- **En-tête** : cinq lignes. Ce qui est inconnu (date, intervenant) n'y est pas. Le nombre de pages aide à voir qu'on a une autre version du PDF.
- **`## p. <page> — <partie>`** à chaque changement de page ou de partie, dans l'ordre de la vidéo : une page peut revenir. `<page>` est le rang dans le PDF. « Début du cours » avant la première partie. Aucune autre ligne ne commence par `## ` ni par `===`.
- **`### Diapo <n> (<minute>) : <titre>`**, puis son texte. « (suite) » si une partie s'est ouverte sans changer de diapo. Un numéro qui manque : rien n'a été dit de cette diapo.
- **« Page non sûre. »** : la page n'a pas été reconnue avec certitude (`page_sure`, `references/formats/pivot-json.md`). La diapo est rangée avec celle d'avant ; en tête de cours, avec la suivante.
- **`## Page inconnue — <partie>`** partout, si aucune page du cours n'est sûre. La cinquième ligne de l'en-tête le dit alors.
- **`[NON TRANCHÉ]`**, une ligne par point ouvert, après le texte de sa diapo : ce qui a été entendu, puis ce qui s'y oppose et d'où cela vient, « Écoute incertaine. » pour un doute. Le conseil n'y est jamais : un agent choisirait à la place de la personne.
- **Vidéo sans diapo** : `### Partie <n> (<minute>)`, une par tranche de dix minutes, sous « Page inconnue ».

N'y sont jamais : un lien, l'adresse de la vidéo, une image, le résumé, la transcription brute.

## Quand il n'est pas écrit

L'export dit pourquoi, retire l'ancien, et fait le reste :

- pas de PDF du support, ou plusieurs : un repère ne dirait pas duquel. Le support est celui de `support`, sinon le seul document dont le nom commence par « Support - » ;
- des pages qui viennent d'un autre fichier que ce PDF ;
- un contrôle raté : repère illisible ou page que le PDF n'a pas, texte ou point non tranché absent, marque ⚠ ou image restée.
