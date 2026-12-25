# Le dossier d'export d'un cours

Tout ce qui se lit, s'imprime ou se donne à un autre programme. Écrit par `3-exporter-dossier.py` et `3-exporter-pdf.py`, à partir de `pivot.json` et des fichiers qu'il désigne. Il se refait à tout moment : une correction faite ici est perdue au prochain export, et ne change pas le PDF. Corriger par la page d'écoute ou en le demandant à Claude.

```
<racine des exports>/IFSI/S3/UE 2.11/CM 4/
  IFSI - S3 - UE 2.11 Pharmacologie - CM 4 Médicaments du tube digestif - Données du cours.json
  … - PDF transcrit.pdf
  … - Audio du cours.m4a
  images/001_00-00-00_titre-de-la-diapo.png
```

## Les noms

`<périmètre> - <arborescence, formes longues> - <type>.<extension>`, dans des dossiers aux formes courtes (`cours.perimetre` et `cours.arborescence`, `references/formats/pivot-json.md`). Plusieurs fichiers d'un même type : un numéro suit le type (« Support de cours 2 »).

**« (provisoire) »** suit le type tant que le cours n'est pas définitif (`etat.version`), pour les fichiers qui changent quand la personne tranche : `pdf`, `texte`, `corrections`, `resume`. « … - PDF transcrit (provisoire).pdf » laisse sa place à « … - PDF transcrit.pdf » au premier export définitif, ici comme dans une livraison. Ces fichiers disent aussi leur version au début, et le PDF sur chaque page. Dans le PDF et dans `texte`, chaque point ouvert a un encadré **Écart** qui finit par « Pas de décision humaine prise. ».

| Clé | Type, dans le nom | Contenu |
|---|---|---|
| `donnees` | Données du cours (`.json`) | tout le cours en données, et les noms des autres fichiers |
| `pdf` | PDF transcrit (`.pdf`) | s'il est voulu : page de garde, fiche technique, sommaire, résumé, texte, corrections et décisions, notice |
| `texte` | Cours complet rédigé (`.md`) | le cours, diapo par diapo, avec ses images et ses encadrés |
| `corrections` | Corrections et doutes (`.md`) | ce qui a été corrigé, tranché, ou reste ouvert |
| `resume` | Résumé du cours (`.md`) | une liste à puces par partie |
| `transcription` | Transcription brute non corrigée (`.md`) | ce que la machine a entendu, erreurs comprises : pas un texte à étudier |
| `support`, `documents` | Support de cours, Document complémentaire | les fichiers donnés pour ce cours, s'ils ont été gardés |
| `texte_des_documents` | Texte extrait des documents (`.md`) | leur texte, page par page |
| `sous_titres` | Sous-titres d'origine | ceux reçus avec la vidéo, s'ils ont été gardés |
| `audio`, `video` | Audio du cours, Vidéo du cours | l'enregistrement |
| `images` | dossier `images/` | une image par diapo, et le logo de l'organisme ; leurs noms ne changent pas |

## « Données du cours »

Un programme ne devine aucun nom : il cherche le seul fichier qui finit par ` - Données du cours.json`. C'est `pivot.json`, où `fichiers` donne les noms de ce dossier, sous les clés du tableau :

```
"fichiers": {"pdf": {"nom": "… - PDF transcrit.pdf", "version": "definitif", "protege": false},
             "texte": {"nom": "… - Cours complet rédigé.md", "version": "definitif"},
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
- Deux cours qui donnent le même dossier : le second reçoit « (2) ».

## Longueur des chemins

- Dans le dossier d'export, aucun titre n'est coupé. Limites : 246 caractères pour le dossier, 255 pour un nom. Au-delà, le script refuse : prendre une racine plus courte. Un fichier dont le chemin dépasse 259 caractères s'ouvre par son nom court, que Windows lui donne ; si le disque n'en donne pas, la règle d'une livraison s'applique.
- Dans une livraison, 259 caractères au plus pour le chemin entier : le titre est coupé à la fin d'un mot (« … »), sans descendre sous 40 caractères, puis le nom de l'UE est retiré, puis le script refuse.

## Une livraison

`3-exporter-dossier.py <cours> <destination>` : une copie, dans un dossier qui porte la forme courte du cours (« CM 4 »), sans audio ni vidéo sauf avec `--complet`. Avec `--pdf-seul`, le PDF seul, directement dans la destination.

Tout cela contient le travail d'autrui : `cours.partage` dit à quelles conditions il se partage.
