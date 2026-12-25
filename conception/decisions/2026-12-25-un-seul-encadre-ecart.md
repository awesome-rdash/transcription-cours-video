# Un seul encadré, « Écart » (25 décembre 2026)

Change `2026-12-25-encadre-ecart.md` sur un point : l'encadré existe aussi avant la décision, écrit par l'export.

## Pourquoi

Il y avait deux encadrés, « Doute » et « Écart », et rien pour un point pas encore tranché. Pour un lecteur, c'est la même chose : ce qui a été entendu ne va pas avec la diapo ou une source. « HAS, 2023 » ne disait pas non plus de quel document il s'agit.

## Ce qui a été décidé

- **Un seul titre, une seule couleur.** L'état se lit à la dernière ligne : ce qui est retenu et par qui, « Doute maintenu : », ou « Pas de décision humaine prise. ».
- **Première ligne** : « à l'oral : … », ou « mal entendu : … » quand on ne sait pas ce qui a été dit.
- **La valeur qui diffère est en gras, et la source a son titre complet.** Le contrôle signale un titre qui manque, sans bloquer.
- **L'encadré d'un point ouvert n'est écrit nulle part** : l'export le fait depuis `points`, le PDF et « Cours complet rédigé » le montrent à la même place. Tranché, il disparaît seul. Dans un lot, « Pas de décision humaine prise. » est une erreur.
- **Les deux types restent dans les données et dans la page d'écoute** : on réécoute un doute, on compare un écart.
- **Le résumé ne change pas** : ❓ devant un doute maintenu.
- **La clé `legendes.doute` du pivot reste**, réécrite : la retirer changerait le format. Les fichiers du skill n'affichent plus que la légende « Écart ».

## Ce qui a été écarté

- Un module d'encadrés dans `pdf/` et son pendant en Markdown, comme le prévoyait le plan : le PDF met en page le Markdown du cours rédigé, un seul module suffit (`phase3/markdown/encadrer_points_ouverts.py`).
- Une couleur ou un trait à part pour les points ouverts : la dernière ligne le dit.

## Ce qui reste ouvert

- Un chiffre dit autrement que sur la diapo : `ecart` ou `doute` ? La règle est floue, les relecteurs hésitent. À trancher par la personne.
- Les encadrés Écart déjà écrits n'ont pas la nouvelle forme : un agent de génération les reprendra, avec l'accord de la personne.
