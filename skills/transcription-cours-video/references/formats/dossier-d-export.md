# Le dossier d'export d'un cours

Tout ce qui se lit, s'imprime ou se donne à un autre programme. Écrit par `3-exporter-dossier.py` et `3-exporter-pdf.py`, à partir de `pivot.json` et des fichiers qu'il désigne. Il se refait à tout moment : une correction faite ici est perdue au prochain export, et ne change pas le PDF. Corriger par la page d'écoute ou en le demandant à Claude.

```
<racine des exports>/IFSI/S3/UE 2.11 Pharmacologie/CM 4 Médicaments du tube digestif/
  IFSI - S3 - UE 2.11 - CM 4 Médicaments du tube digestif - Données du cours.json
  … - Cours pour les cartes.md
  … - PDF transcrit.pdf
  … - Audio du cours.m4a
  images/001_00-00-00_titre-de-la-diapo.png
```

## Les noms

`<périmètre> - <arborescence> - <type>.<extension>`. `cours.perimetre` et `cours.arborescence` donnent le nom des dossiers et celui des fichiers (`references/formats/pivot-json.md`) : avec les réglages de l'exemple, l'UE porte son nom dans le dossier, et seulement son numéro dans les fichiers. Plusieurs fichiers d'un même type : un numéro suit le type (« Support de cours 2 »).

**« (provisoire) »** suit le type du PDF tant que le cours n'est pas définitif (`etat.version`). « … - PDF transcrit (provisoire).pdf » laisse sa place à « … - PDF transcrit.pdf » au premier export définitif, ici comme dans une livraison. Le PDF le dit aussi au début et sur chaque page. « Données du cours » et « Cours pour les cartes » gardent toujours le même nom, pour être retrouvés : leur version est dedans. Dans le PDF, chaque point ouvert a un encadré **Écart** qui finit par « Pas de décision humaine prise. ».

| Clé | Type, dans le nom | Contenu |
|---|---|---|
| `donnees` | Données du cours (`.json`) | tout le cours en données, et les noms des autres fichiers |
| `pdf` | PDF transcrit (`.pdf`) | s'il est voulu : page de garde, fiche technique, notice, sommaire, résumé, texte, corrections et décisions |
| `cartes` | Cours pour les cartes (`.md`) | le texte rédigé, rangé par page du support, pour un générateur de cartes (`references/formats/cours-pour-les-cartes.md`). Absent si un repère de page serait faux ou impossible : l'export dit pourquoi |
| `support`, `documents` | Support de cours, Document complémentaire | les fichiers donnés pour ce cours, s'ils ont été gardés |
| `texte_des_documents` | Texte extrait des documents (`.md`) | leur texte, page par page |
| `sous_titres` | Sous-titres d'origine | ceux reçus avec la vidéo, s'ils ont été gardés |
| `audio`, `video` | Audio du cours, Vidéo du cours | l'enregistrement |
| `images` | dossier `images/` | une image par diapo, et le logo de l'organisme ; leurs noms ne changent pas |

## « Données du cours »

Un programme ne devine aucun nom : il cherche le seul fichier qui finit par ` - Données du cours.json`. C'est `pivot.json`, où `fichiers` donne les noms de ce dossier, sous les clés du tableau :

```
"fichiers": {"pdf": {"nom": "… - PDF transcrit.pdf", "version": "definitif", "protege": false},
             "cartes": {"nom": "… - Cours pour les cartes.md", "version": "definitif"},
             "support": [{"nom": "… - Support de cours.pdf", "nom_d_origine": "diapos.pdf"}],
             "video": [{"absent": "retiré du dossier du cours"}],
             "audio": {"nom": "… - Audio du cours.m4a"},
             "images": "images/", "image_de_l_organisme": "images/logo.png"}
```

- `version` : `etat.version` au moment de l'export, `provisoire` ou `definitif`. `absent` : pourquoi le fichier n'est pas là. `support`, `documents`, `sous_titres` et `video` sont des listes.
- Les chemins `diapos[].image` partent de ce dossier.
- `a_retirer` : d'anciens fichiers qu'un programme tenait ouverts, retirés au prochain export.

## Ce qui est lié, copié, retiré

- **L'audio et la vidéo sont des liens physiques** : le même fichier que dans le dossier du cours, sous un second nom. Les modifier ici les modifie là-bas. Supprimer ce dossier ne les supprime pas. Disque qui ne le permet pas (autre disque, clé, partage réseau) : l'audio est copié, la vidéo est notée `absent`, sauf avec `--copier-la-video`.
- **Un nom qui change** (titre, UE ou numéro corrigé) : les anciens fichiers sont retirés, et le dossier renommé. Seuls ceux que « Données du cours » liste peuvent l'être : un fichier posé là par la personne reste. L'audio n'est retiré que si un autre vient d'être posé.
- Un PDF plus ancien que `pivot.json` est retiré : il ne dit plus la même chose.
- Un cours changé depuis son assemblage (lot, information, retour de la page d'écoute) ne s'exporte pas : relancer l'assemblage.
- Deux cours qui donnent le même dossier : le second reçoit « (2) ». Le même cours enregistré une autre année : l'année de sa vidéo, « CM 4 Médicaments du tube digestif (2025) ».

## Longueur des chemins

- 259 caractères au plus pour le chemin entier. Au-delà, le titre est coupé dans le nom du dossier, à la fin d'un mot (« … ») ; celui des fichiers reste entier. Pareil dans une livraison.
- S'il resterait moins de 15 caractères au dossier, il n'est pas coupé. Dans le dossier d'export, un fichier trop long s'ouvre alors par son nom court, que Windows lui donne. Limites : 246 caractères pour le dossier, 255 pour un nom ; au-delà, le script refuse, prendre une racine plus courte.
- Sans nom court (certains disques), dans une livraison ou avec `--pdf-seul` : le titre des fichiers est coupé, sans descendre sous 40 caractères, puis le nom de l'UE est retiré s'il y est, puis le script refuse.

## Une livraison

`3-exporter-dossier.py <cours> <destination>` : une copie, dans un dossier au nom du cours (« CM 4 Médicaments du tube digestif »), sans audio ni vidéo sauf avec `--complet`. Avec `--pdf-seul`, le PDF seul, directement dans la destination.

Tout cela contient le travail d'autrui : `cours.partage` dit à quelles conditions il se partage.
