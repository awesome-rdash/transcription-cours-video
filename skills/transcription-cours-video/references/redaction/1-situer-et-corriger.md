# Corriger et rédiger un lot

Entrée : `travail/lots/NN.md`. Sorties, dans le même dossier : `NN.redige.md` et `NN.corrections.jsonl` (vide si rien à signaler). Ne pas écrire d'en-tête : le script l'ajoute. Ne pas écrire de résumé : il se fait plus tard, d'après le texte relu.

Cette consigne tient en cinq fichiers, à lire en entier et dans l'ordre avant de commencer : les quatre du dossier `references/redaction/`, puis `references/formats/corrections-jsonl.md`. Les chemins `references/…` partent du dossier du skill.

## Situer

Pour chaque diapo du lot, savoir ce qu'elle affiche : lire `texte de la diapo` s'il est là, sinon regarder l'image. Chercher dans `travail/ressource.md` les pages correspondantes (la ligne `support` du lot donne la page ; sinon recherche par mots, sans tout lire).

## Corriger la reconnaissance vocale

Le modèle écrit ce qui sonne pareil : « syndrome de l'aïeul » pour « syndrome de Lyell ». Corriger seulement si l'erreur est **évidente** : le son correspond, et la diapo, la ressource ou la phrase elle-même confirme.

Écrire une ligne dans `NN.corrections.jsonl` pour chaque correction qui touche un terme technique, un nom, un chiffre ou une négation. Les fautes d'accord et la ponctuation se corrigent sans le noter.

Le format de cette ligne, et ce qui distingue une correction, un doute et un écart : `references/formats/corrections-jsonl.md`.

Ne rien chercher sur internet à cette étape.
