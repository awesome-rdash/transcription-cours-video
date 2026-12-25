# Informations du cours : `travail/infos.json`

Ce que `0-suivre-cours.py creer` reçoit sur l'entrée standard, à l'étape 1 :

```
{"titre": "", "lien": "", "date_video": "AAAA-MM-JJ", "intervenant": "", "auteurs_support": [], "organisme": "",
 "diplome": "", "annee_etude": "", "annee_universitaire": "", "semestre": "", "ue_numero": "", "ue_nom": "",
 "type": "CM, conférence, formation...", "numero": "", "ressource": "nom et version", "accord": "", "partage": "", "realise_par": "", "modele": "large-v3-turbo", "sources_externes": false, "ecoute_humaine": false, "pdf": false}
```

`modele` : `"large-v3-turbo"` ou `"large-v3"`. `sources_externes` et `ecoute_humaine` : `true` ou `false`. `pdf` : `false`, `true` ou `"protégé"`. Omettre les champs vides. `fichier` remplace `lien` pour un fichier local. `0-suivre-cours.py completer <cours>` ajoute ou corrige ensuite.

Champs écrits par `3-repartir-cours.py` seulement, jamais à la main (`references/repartir-les-cours.md`) :

- `contenu_verifie` : `true` une fois le contenu comparé au titre. Sans lui, pas de rédaction.
- `extraits` : dans un cours recomposé, les vidéos d'où il vient, avec leur début et leur fin en secondes. Affiché dans le texte, le résumé et le PDF sous « Vidéos d'origine ».
- `repartie_dans` : dans une vidéo répartie, les identifiants des cours qui en sont tirés.

Champs remplis plus tard : `redaction_modele`, `redaction_effort`, `relecture_modele`, `resume_modele` et `manques` (`etapes/5-relire.md`), `relecture_humaine` (`etapes/6-trancher.md`).
