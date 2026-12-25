# Les sources d'un cours : `sources/`

Tout ce qui a été récupéré pour ce cours. Écrit aux étapes 1 et 2, lu ensuite. Une nouvelle plateforme est prise en charge quand elle écrit ces fichiers.

| Fichier | Contenu |
|---|---|
| `audio.<ext>` | l'enregistrement. Seul obligatoire, jamais supprimé |
| `video.<ext>`, ou `video-1.<ext>`, `video-2.<ext>` | la vidéo, si elle a été récupérée ; la personne peut ne pas la garder |
| `diapos.json` | les diapos, voir plus bas. Absent, ou vide, pour un audio sans image : le texte est coupé en parties de dix minutes |
| `horodatages.json` | ce que la plateforme sait des diapos et du montage : `videos` (`fichier`, dans ce dossier, et `segments`) et `diapos` (`t`, `titre`, `texte`) |
| `ressource.md` | le texte des documents donnés, page par page, sous des titres `## <fichier>, page <n>` |
| `sous-titres.jsonl` | des sous-titres existants, pris au lieu de transcrire. Première ligne : `{"langue": "fr", "origine": "fournis avec la vidéo"}`. Les suivantes : `{"debut": 1.5, "fin": 4, "texte": ""}`, en secondes |
| `support/` | les fichiers du support projeté, tels que reçus |
| `documents/` | les autres documents donnés, tels que reçus |
| `sous-titres-origine.<ext>` | les sous-titres, tels que reçus |
| `captures/`, `pages/` | pour chaque diapo qui a une page du support : l'image de la vidéo, et celle de la page |
| `planche-01.png`, `support-01.png`… | des planches pour contrôler les diapos d'un coup d'œil |

- Les fichiers reçus sont gardés par un lien physique, qui ne prend pas de place, ou par une copie s'ils sont sur un autre disque. Un lien est le même fichier que l'original : modifier l'un change l'autre. Deux fichiers différents du même nom : le second devient « nom (2).pdf ».
- Un document impossible à garder, parce que son chemin est trop long par exemple, est signalé. Le cours se fait quand même ; l'export dit que ce fichier est absent.
- L'adresse d'un flux n'est jamais dans ce dossier.

## `diapos.json`

Une liste, dans l'ordre du cours :

```
{"n": 1, "debut": 12.5, "titre": "", "texte": "", "image": "images/001_00-00-12_titre.png",
 "support": {"fichier": "diapos.pdf", "page": 3, "note": 0.98, "pris": "page",
             "capture": "sources/captures/00-00-12_125.png", "image": "sources/pages/00-00-12_125.png"}}
```

- `debut` : en secondes. `titre` et `texte` : `null` s'ils sont inconnus. Les chemins partent du dossier du cours.
- `support` : absent si aucune page ne correspond. `pris` : `page` si l'image montrée vient du support, `capture` si elle vient de la vidéo. `note` : la ressemblance entre les deux.
