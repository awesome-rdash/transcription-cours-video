# Le dossier d'export (25 décembre 2026)

## Pourquoi

Les fichiers à lire (`texte-redige.md`, `document.pdf`…) étaient mêlés aux fichiers de travail, sous des noms qui ne disaient pas de quel cours il s'agit. Le site et le générateur de cartes lisaient le dossier de travail, donc cassaient à chaque rangement.

## Ce qui a été décidé

- **Les exports ne lisent que `pivot.json`** et les fichiers qu'il désigne. Le texte rédigé, le résumé, les corrections et le PDF se refont depuis lui. Modifier un `.md` exporté ne change pas le PDF.
- **Un dossier par cours, à part**, sous une racine courte, sur le même disque. Le nom long est dans les fichiers, le nom court dans les dossiers : c'est la longueur du dossier qui empêche Windows d'ouvrir un fichier (mesures dans le plan, section 4.6).
- **L'audio et la vidéo sont des liens physiques** : aucune place en plus. Un lien est le même fichier : rien ne s'écrit jamais en ouvrant un ancien fichier (`socle/fichiers.py`), et l'audio exporté ne part que si un autre vient d'être posé.
- **On ne retire que ce qu'on a posé** : la liste est dans « Données du cours ». Un nom qui sort du dossier arrête l'export.
- **`exports.json` porte les choix de sortie** (`pdf`, racine, livraisons), hors d'`infos.json` et du pivot : ajouter un export ne touche ni la rédaction ni le contrat.
- **Un cours est « fait » quand son pivot existe**, quels que soient les exports voulus.
- **`fiche-technique.json` et les quatre fichiers de la racine disparaissent.** `transcription-brute.md` reste : on le lit avant la rédaction. Il est copié tel quel, sans refaire son en-tête.
- **La reprise est coupée en deux** : `reprise.js` intègre et contrôle, `3-exporter-cours.js` exporte. L'orchestrateur enchaîne.
- **Une source dit son `apport`** à part de `justification` : avec deux sources, on ne savait plus laquelle disait quoi.
- **La racine des exports n'est jamais devinée** : sans réponse de la personne ni règle des réglages, le script refuse.

## Ce qui a été écarté

- Lire encore `travail/ecoute.json` au moment du PDF, comme avant : l'export ne lit que l'état noté à l'assemblage. Une correction écrite dans la page après l'assemblage n'arrête donc plus le PDF. L'étape 7 dit de relancer l'assemblage.
- Vider les dossiers laissés vides quand un cours change d'UE : sans gravité, et supprimer un dossier est un risque.

## Ce qui reste ouvert

- Les fichiers d'origine (support, documents, sous-titres) ne sont pas encore gardés par la récupération : ils s'exporteront dès que le pivot les désignera.
- Le PDF et les Markdown provisoires.
