# L'export provisoire (25 décembre 2026)

## Pourquoi

Un point à trancher ou une correction pas reportée interdisait le PDF. La personne ne pouvait donc pas lire le document avant de décider. L'état « provisoire » était calculé dans `pivot.json` depuis le lot D, sans que rien ne le montre.

## Ce qui a été décidé

- **Un cours provisoire s'exporte, et le dit partout** : « (provisoire) » dans les noms des fichiers qui changent quand la personne tranche, en-tête des Markdown, page de garde, fiche technique et bas de chaque page du PDF. L'export définitif retire les fichiers provisoires, dans le dossier d'export comme dans une livraison.
- **`--definitif`** refuse un cours provisoire et affiche ses raisons. Sans l'option, l'agent ne donne une version provisoire que si la personne la demande.
- **Deux bandeaux dans la fiche technique** : « Version provisoire » et ses raisons, au-dessus du bandeau rouge « Pas de relecture humaine », qui ne change pas (`2026-12-25-bandeau-sans-relecture.md`). Ils ne disent pas la même chose : un cours définitif peut n'avoir aucune relecture humaine.
- **Un cours changé depuis son assemblage ne s'exporte pas, provisoire ou non.** Le lot E ne lisait plus que l'état noté à l'assemblage : une correction écrite ensuite dans la page d'écoute manquait au PDF, sans rien dire. Les deux scripts d'export comparent les dates : un texte, un résumé, des corrections ou des informations plus récents que `pivot.json` les arrêtent, ainsi que des retours en attente dans la page d'écoute. Écouter sans rien écrire n'arrête rien. Choisir un export (`exports.json`) non plus : `infos.json` n'est réécrit que si une information change.
- **La reprise s'arrête toujours après le contrôle.** Avant, un cours sans PDF voulu était livré par la reprise même avec un point ouvert. Maintenant, l'orchestrateur lance l'export, avec `definitif: true` pour les cours sans point ni question, et sans lui seulement si la personne demande une version provisoire.
- **`reecoute_a_faire`**, dans les informations du cours, est déjà une raison de « provisoire ». Rien ne l'écrit encore : c'est le travail du lot G.

## Ce qui a été écarté

- Garder un refus propre au PDF : la règle serait différente pour le même texte en Markdown.
- Noter dans `pivot.json` une empreinte des fichiers lus : plus sûr que les dates, mais un champ de plus dans le contrat. Une copie du dossier qui perd les dates fait au pire relancer l'assemblage, qui prend une seconde.

## Ce qui reste ouvert

- Écouter encore après une note déjà connue de l'assemblage refuse l'export, alors que rien de nouveau n'est écrit.
