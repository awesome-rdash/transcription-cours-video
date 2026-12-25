# Trois niveaux de relecture (25 décembre 2026)

## Pourquoi

Deux réglages indépendants, `sources_externes` et `ecoute_humaine`, demandaient deux questions, et rien ne disait ce qu'un cours avait reçu. Une recherche sans résultat ne laissait aucune trace. Une seconde écoute reportée n'était écrite que dans le résultat du workflow.

## Ce qui a été décidé

- **Un champ, `niveau`**, 1, 2 ou 3, à la place des deux. 3 par défaut. Toute autre valeur est refusée, 4 compris : ce niveau n'existe pas encore. La table et l'ordre des passes sont dans `etapes/5-relire.md`, et là seulement.
- **Une seule question**, qui nomme les sources qui serviraient à ce cours.
- **Le niveau dit ce qui est attendu, jamais ce qui est fait.** Ce qui est fait se lit dans `relecture_modele`, `relecture_humaine` et les sources consultées. Baisser le niveau n'efface rien.
- **Aux niveaux 2 et 3, un cours est provisoire tant qu'il n'a pas été écouté en entier.** C'est donc le cas par défaut. Qui ne veut répondre qu'aux points prend le niveau 1.
- **Ouvrir tout un cours de niveau 1 le fait passer au niveau 2**, par `ouvrir` sans `--doutes`. La page qui liste les cours ne change rien : cliquer pour regarder n'est pas demander.
- **`travail/sources-consultees.json`** : chaque source ouverte, même sans résultat. Le PDF a deux lignes, sources consultées et sources citées. Sans ce fichier, il écrit « non notées pour ce cours », seulement si le niveau est 3 ou si des sources sont citées. Une liste vide dit autre chose : la recherche est faite, aucune source n'a été ouverte.
- **`reecoute_a_faire`** : `true` quand Whisper n'a pas pu réécouter, `false` une fois fait, avant l'assemblage.
- **Un workflow ne monte pas à 3 un cours déjà relu** : il n'y ferait pas la recherche dans les sources, et la fiche le laisserait croire.

## Ce qui a été écarté

- Des sources externes sans écoute prévue : cette combinaison n'est plus un niveau. Elle s'obtient en baissant le niveau à 1 après la recherche.
- Lire encore les anciens champs : la migration les convertit. D'ici là, un cours sans `niveau` vaut 3.
- Arrêter l'assemblage d'un cours de niveau 3 sans liste des sources : les anciens cours n'en ont pas. Le PDF le dit.

## Ce qui reste ouvert

- Pas essayé avec de vrais agents : une liste des sources consultées écrite par eux, un cours monté au niveau 3.
