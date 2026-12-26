# L'heure de chaque paragraphe (26 décembre 2026)

## Pourquoi

Le site allume le texte pendant l'écoute. La personne veut y voir le texte rédigé, jamais la transcription exacte. Or seules les paroles ont une heure, et le texte ne suit pas toujours leur ordre : un complément dit au milieu d'une liste est écrit après elle.

## Ce qui a été décidé

- **`diapos[].blocs`** : chaque paragraphe ou puce, et les moments où il est dit. Une clé de plus : `format` ne change pas.
- **Calculé à l'assemblage**, d'après les mots communs au paragraphe et aux paroles de sa diapo. Aucune consigne de rédaction ne change, et les cours déjà rédigés en profitent.
- **L'ordre du texte est préféré, pas obligatoire** : sauter un paragraphe coûte 1, revenir en arrière coûte 3.
- **Pas d'heure inventée** : sans mot reconnu, la liste est vide. Un titre de partie n'en a jamais.
- **Un seul découpage** : celui de la page d'écoute, passé dans `texte_de_travail/`.

## Ce qui a été mesuré

Sur 51 cours rédigés, avec les corrections dont l'heure est notée et dont le mot n'est que dans un paragraphe :

| Mesure | Résultat |
|---|---|
| le passage trouvé contient l'heure notée (877 corrections) | 83 % |
| le site allumerait ce paragraphe (821 corrections notées au début d'une parole) | 82 % |
| ce paragraphe ou son voisin | 94 % |
| paragraphes sans heure | 22 % |

Changer les coûts (0 à 5) déplace le premier chiffre de moins de deux points : pas de réglage plus fin.

## Ce qui a été écarté

- Estimer l'heure par la longueur du texte : 72 % à l'essai.
- Demander l'heure au rédacteur : tous les cours seraient à refaire.

## Ce qui reste ouvert

- Une parole dure 7 secondes en médiane, 28 au plus. Quand elle couvre plusieurs puces, une seule s'allume : c'est la première cause d'erreur dans les cas lus.
- Une puce s'allume avec ses sous-puces.
- L'essai à l'oreille par la personne : à faire avant de refaire tous les cours.
