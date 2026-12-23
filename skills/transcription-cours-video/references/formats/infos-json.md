# Informations du cours : `travail/infos.json`

Ce que `0-suivre-cours.py creer` reçoit sur l'entrée standard, à l'étape 1 :

```
{"titre": "", "lien": "", "date_video": "AAAA-MM-JJ", "intervenant": "", "auteurs_support": [], "organisme": "",
 "diplome": "", "annee_etude": "", "annee_universitaire": "", "semestre": "", "ue_numero": "", "ue_nom": "",
 "type": "CM, conférence, formation...", "numero": "", "ressource": "nom et version", "accord": "", "partage": "", "realise_par": "", "modele": "large-v3-turbo", "sources_externes": false, "ecoute_humaine": false, "pdf": false}
```

`modele` : `"large-v3-turbo"` ou `"large-v3"`. `sources_externes` et `ecoute_humaine` : `true` ou `false`. `pdf` : `false`, `true` ou `"protégé"`. Omettre les champs vides. `fichier` remplace `lien` pour un fichier local. `0-suivre-cours.py completer <cours>` ajoute ou corrige ensuite.

Champs remplis plus tard : `redaction_modele`, `redaction_effort`, `relecture_modele`, `resume_modele` et `manques` (`etapes/5-relire.md`), `relecture_humaine` (`etapes/6-trancher.md`).
