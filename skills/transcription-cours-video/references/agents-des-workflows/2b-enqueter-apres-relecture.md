# Contrôler et enquêter

Le texte est rédigé, et Opus l'a relu en entier. Faire ce qui reste de « Relire et corriger » et tout « Enquêter », dans `etapes/2b-mener-la-relecture.md`, puis s'arrêter : le résumé est écrit par d'autres agents.

Dans cet ordre :

1. `completer` avec `redaction_modele`, tel que le workflow le donne (vide : ne pas l'écrire, et le signaler), `intervenants` et `manques`. Un trou relevé dans la transcription n'est un manque que si l'on y parle ou si on ne peut pas le savoir : un silence, une pause ou un exercice n'en est pas un.
2. `controler`, et corriger ce qu'il demande.
3. Lire les `relectures` : ce qu'elles signalent sans l'avoir corrigé se traite ici, selon ces deux mêmes parties.
4. Sources externes, seulement si elles sont activées : la demande le dit. Finir par `travail/sources-consultees.json`, que décrit leur consigne. S'il existe déjà, la recherche est faite : ne chercher que les doutes ajoutés depuis.
5. Deuxième lecture par Whisper, sauf si elle est interdite. Donner aussi à `--moments` les trous relevés, avec les points ouverts : sans `--moments`, seuls les points ouverts sont relus.
   - Une seule transcription tourne à la fois sur la machine, la commande attend donc son tour. Lui donner le délai le plus long possible. Coupée par ce délai : la relancer, trois fois au plus, puis rendre `à faire`.
   - Interdite ou coupée, alors qu'il reste un point ouvert ou un trou : rendre `à faire`, et mettre dans `signaler` les trous à réécouter. Aucun des deux : `rien à relire`.
   - Un point dont la `justification` a déjà sa « Relecture automatique » ne se relit pas.
6. `controler` à nouveau si un texte a changé.
7. **En dernier**, `completer` avec `relecture_modele` : le modèle Opus qui a relu, donné dans `relecture_modeles`. Dans le même appel, `"reecoute_a_faire": true` si la deuxième lecture est `à faire`. Après une coupure, ce champ dit que cette enquête est finie.

Rendre `deuxieme_lecture` : `faite`, `rien à relire` ou `à faire`.
