# L'heure de chaque paragraphe (26 décembre 2026)

## Pourquoi

Le site allume le texte pendant l'écoute. La personne veut y voir le texte rédigé, jamais la transcription exacte. Or seules les paroles ont une heure, et le texte ne suit pas toujours leur ordre : un complément dit au milieu d'une liste est écrit après elle.

Première version, le même jour : une heure calculée à l'assemblage, d'après les mots communs au paragraphe et aux paroles. La personne a écouté cinq passages et l'a jugée mauvaise. Ce calcul est retiré (`caler_blocs.py`).

## Ce qui a été décidé

- **Un agent Sonnet note les heures, d'après le sens**, une fois le texte rédigé, relu par Opus et vérifié. Il lit ce qui est dit en lignes de 2 à 4 secondes, et rend la première et la dernière ligne de chaque paragraphe.
- **Ni le rédacteur ni le relecteur ne voient d'heures.** La première idée était une marque dans le texte, posée par le rédacteur et gardée par le relecteur. La personne l'a refusée : trop de contexte pour Opus, au risque de gêner la relecture.
- **Les heures sont à part du texte**, dans `travail/heures/`, avec le texte de chaque paragraphe. Le PDF, les cartes et la page d'écoute n'ont donc aucune marque à cacher.
- **Après une correction**, un paragraphe déplacé d'une diapo ou ressemblant à 80 % garde son heure. Les autres se redatent, eux seuls. Un paragraphe coupé en deux est sous ce seuil : son heure couvrirait aussi l'autre moitié.
- **Rien ne s'allume pendant une digression**, sauf si l'intervenant revient ensuite au même paragraphe : il reste alors allumé (demande de la personne).
- **Le texte ne remonte pas pour un bref rappel** : un retour de moins de 8 secondes à un paragraphe déjà dit laisse allumé celui d'avant. La personne a jugé faux un passage aux heures justes, à cause de ces sauts.
- **L'heure des mots de Whisper est gardée** dans `segments.jsonl` (`mots`). Une transcription d'avant ne l'a pas : l'heure des lignes s'y calcule d'après le nombre de lettres. Pas de nouvelle transcription pour cela.
- **Le script refuse** une heure qui n'ouvre aucune ligne, un paragraphe oublié, deux paragraphes sur deux lignes de suite. Il signale un 🗣 « non dit », une heure loin de sa diapo, plus d'une minute de parole sans texte.
- **Des heures manquantes ne bloquent rien** : seul le site s'en sert. L'assemblage le dit.
- **`diapos[].blocs`** garde sa forme et `format` ne change pas. Un passage dit maintenant quand allumer et quand éteindre.

## Ce qui a été mesuré

Cinq lots de cinq cours, 2 373 secondes, comparés à une référence faite à l'heure réelle des mots :

| Ce que le site allumerait | Calcul d'avant | Agent | Agent, avec l'heure des mots |
|---|---|---|---|
| le bon paragraphe, ou rien pendant une digression | 74 % | 91 % | 94 % |
| le bon, à 1,5 s près | 6 % | 4 % | 3 % |
| un mauvais paragraphe | 16 % | 1 % | 1 % |
| un paragraphe pendant une digression | 4 % | 0 % | 0 % |
| rien, à tort | 0 % | 4 % | 2 % |

- Avec les deux règles demandées ensuite (aparté, bref rappel), 89 % et 2 % de mauvais paragraphe pour l'agent sans l'heure des mots : la référence compte comme une erreur ce que la personne préfère.
- Heure calculée d'après les lettres : 0,3 s d'erreur médiane, 1,5 s au plus 19 fois sur 20 (9 924 mots).
- Sur 1 552 heures, 3 étaient mal recopiées. Le script les a toutes trouvées.
- Coût : environ 100 000 jetons Sonnet et une minute pour trois lots.
- À l'oreille, huit passages jugés : 6 justes, 1 un peu décalé, 1 faux (les sauts en arrière, corrigés depuis). Puis, sur vingt nouveaux passages tirés au hasard, la personne en a écouté quelques-uns : « ça semble très bon ».

## Ce qui a été écarté

- Des lignes plus courtes, ou coupées avant « et puis », « donc » : 0,5 point de mieux au plus, pour un tiers de lignes en plus.
- Aligner l'audio une seconde fois pour avoir l'heure des mots des anciens cours : 7 minutes par cours, pour 3 points.

## Ce qui reste ouvert

- **Les cours déjà rédigés** : reporté par la personne. Même outil, après leur migration : environ 7 millions de jetons Sonnet pour 49 cours.
- Une puce s'allume avec ses sous-puces.
- Un paragraphe dit dans le lot voisin, à la frontière de deux lots, reste « non dit ».
- Le site ne lit pas encore `blocs`.
