# Fiche technique : `fiche-technique.json`

À la racine du dossier du cours. Dit comment et quand le texte a été produit, pour un autre programme, par exemple un site. Écrit dès la fin de la transcription (ou l'import de sous-titres, ou la recomposition d'un cours), sans attendre ni rédaction, ni relecture, ni PDF, puis à chaque `5-controler-et-assembler.py assembler`. **Ne jamais le modifier à la main** : `0-suivre-cours.py completer` corrige `travail/infos.json` et la fiche, sans en changer la date ni la version. Il reste dans le dossier de travail, `livrer` ne le copie pas.

| Clé | Contenu |
|---|---|
| `date` | date et heure de la transcription, puis du dernier assemblage |
| `outil`, `cours`, `transcription`, `redaction`, `verification` | les mêmes que dans `pivot.json` (`references/formats/pivot-json.md`), sans `lots`. `redaction` est absente sur une simple transcription, `verification` tant que le texte n'est pas rédigé |

Dates au format ISO 8601. Une information inconnue est absente, jamais vide. `outil.version` manque sur les fiches créées après coup pour des transcriptions d'avant la 0.10.0, sans PDF pour la donner.

N'y sont pas, exprès : `accord` et les chemins de la machine.
