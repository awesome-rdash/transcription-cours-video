# 2. Extraire les diapos

Une image par diapo :

- horodatages fournis par la plateforme : `2-extraire-diapos.py horodatages <cours> [vidéo]`, liste `[{"t", "titre", "texte"}]` sur l'entrée standard ;
- sinon : `2-extraire-diapos.py detecter <cours> <vidéo>`. Trop ou trop peu de diapos : relancer avec un autre `--seuil` (plus bas, plus de diapos).

**Support projeté fourni** : remplacer les captures par ses pages. Une vidéo au titre suspect (`etapes/0-preparer.md`) attend la fin de l'étape 3 : le support se pose sur le cours recomposé, et c'est celui du vrai cours.

```
<py> <skill>/scripts/2-analyser-support.py remplacer <cours> <support>
```

Une page identique à la capture est prise d'office. Si elle diffère par endroits, elle est seulement proposée. Regarder toutes les planches `travail/support-NN.png` (à gauche la capture, à droite la page), les pages à choisir d'abord :

- différence sans portée (caméra dans un coin, pointeur, animation pas finie) : `2-analyser-support.py page <cours> 3 7` ;
- annotation de l'intervenant, chiffre ou texte modifié depuis : garder la capture, c'est elle qui a été montrée ;
- mauvaise page prise d'office : `2-analyser-support.py capture <cours> 5`.

Aucune correspondance : les captures restent, le dire dans le bilan. Un support reçu plus tard se traite de même, sans refaire la rédaction ; relancer ensuite `5-controler-et-assembler.py assembler`, puis les étapes 7 et 8 si le cours est déjà exporté.

Lire ensuite les planches `travail/planche-NN.png` (neuf diapos par image) et donner les titres manquants : `2-extraire-diapos.py titrer <cours>` avec `{"3": "Titre court", "7": null}`. `null` retire ce qui n'est pas une diapo (caméra, bureau, doublon). Titres courts, repris de la diapo. À finir avant l'étape 4, car les numéros sont ensuite figés.

Sans diapos : pour une démonstration filmée, garder les images qui montrent un geste, un schéma ou un matériel. Si l'image n'apporte rien (intervenant face caméra), sauter cette étape ; le texte est alors découpé toutes les dix minutes.
