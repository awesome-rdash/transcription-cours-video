# Les exports voulus d'un cours : `exports.json`

À la racine du dossier du cours. Ce que la personne veut en sortie, où cela a été exporté, où cela a été livré. Il contient des chemins de la machine : il n'est jamais copié avec un cours.

```
{"pdf": "protégé", "racine": "D:/Cours exportés",
 "dossier": "D:/Cours exportés/IFSI/S3/UE 2.11/CM 4", "livraisons": ["G:/Mon Drive/Cours/UE 2.11/CM 4"]}
```

| Clé | Contenu | Écrit par |
|---|---|---|
| `pdf` | `"oui"` ou `"protégé"` (la personne tape un mot de passe) ; absent, pas de PDF | les réponses de la personne |
| `racine` | où ranger ses cours exportés ; absente, la clé `exports` de la règle d'`emplacements` (`references/formats/reglages-json.md`) | les réponses de la personne |
| `dossier` | le dossier d'export de ce cours, repris à l'export suivant et renommé si le numéro ou l'UE change | `3-exporter-dossier.py`, `7-creer-pdf.py` |
| `livraisons` | chaque fichier ou dossier livré ailleurs : seul ce qui est dans cette liste peut être remplacé | `3-exporter-dossier.py` |

- Les réponses se donnent sous la clé `exports` des informations du cours, à `0-suivre-cours.py creer` ou `completer`, qui les note ici. `null` efface un choix. Les questions : `references/questions-des-exports.md`.
- `0-suivre-cours.py montrer <cours>` affiche ce fichier. Un cours créé avant lui a gardé ses réponses dans `travail/infos.json` (`pdf`, `livres`) : elles sont lues là tant que ce fichier n'existe pas.
