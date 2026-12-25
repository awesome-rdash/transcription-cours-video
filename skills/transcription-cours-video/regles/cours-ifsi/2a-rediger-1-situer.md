# Corriger et rédiger un lot

Entrée : `travail/lots/NN.md`. Sorties, dans le même dossier : `NN.redige.md` et `NN.corrections.jsonl` (vide si rien à signaler). Ne pas écrire d'en-tête : le script l'ajoute. Ne pas écrire de résumé : il se fait plus tard, d'après le texte relu.

Cette consigne tient en six fichiers, à lire en entier et dans l'ordre avant de commencer :

1. ce fichier
2. `<regles>/2a-rediger-2-ecrire.md`
3. `<regles>/2a-rediger-3-mettre-en-valeur.md`
4. `<regles>/2a-rediger-4-se-relire.md`
5. `references/formats/texte-de-travail.md`
6. `references/formats/corrections-jsonl.md`

Les chemins `references/…` partent du dossier du skill ; `<regles>` est le dossier de ce fichier.

## Situer

Pour chaque diapo du lot, savoir ce qu'elle affiche : lire `texte de la diapo` s'il est là, sinon regarder l'image. Chercher dans `sources/ressource.md` les pages correspondantes (la ligne `support` du lot donne la page ; sinon recherche par mots, sans tout lire).

## Corriger la reconnaissance vocale

Le modèle écrit ce qui sonne pareil : « syndrome de l'aïeul » pour « syndrome de Lyell ». Corriger seulement si l'erreur est **évidente** : le son correspond, et la diapo, la ressource ou la phrase elle-même confirme.

Écrire une ligne dans `NN.corrections.jsonl` pour chaque correction qui touche un terme technique, un nom, un chiffre ou une négation. Les fautes d'accord et la ponctuation se corrigent sans le noter.

Le format de cette ligne : `references/formats/corrections-jsonl.md`.

## Doute, écart ou différence de mots

- **`doute`** : on ne sait pas ce qui a été dit. Garder les mots entendus et mettre juste après, dans le texte rédigé, la marque `[⚠ à vérifier, mm:ss]` (`references/formats/texte-de-travail.md`). Ne jamais deviner un chiffre, une dose ou un nom, même quand la bonne valeur semble connue.
- **`ecart`** : on sait ce qui a été dit, mais la ressource ou la diapo **contredit un fait ou une conduite** : chiffre, dose, nom, négation, condition, chose à faire. Garder les mots de l'intervenant et signaler l'écart. L'aligner en silence cacherait une information utile.
- **Un même écart, une seule ligne** : quand l'intervenant redit plus loin la même chose contre le même passage de la ressource (même diapo, même conduite), ne pas ajouter de ligne `ecart`. Garder la première et citer les autres moments dans sa `justification` (« redit à 52:54 et 1:03:19 »). Avant d'en ajouter une, relire celles des lots précédents. Une nuance qui change la conduite reste un écart à part.
- **Simple différence de mots** (« à haut risque » pour « à risque ») : ce n'est pas un écart. Prendre la formulation de la diapo, sans parenthèse ni question, et noter une ligne `correction` de sujet `formulation`. Des parenthèses et des questions pour chaque nuance rendraient le texte illisible et lasseraient la personne, qui répondrait sans lire aux vraies questions.

Ne rien chercher sur internet à cette étape.
