# Informations du cours : `fiche.json`

À la racine du dossier du cours : son identité, ses droits, ses réglages, son avancement.

Ce que `0-suivre-cours.py creer` reçoit sur l'entrée standard (`etapes/1-recuperer-les-sources.md`) :

```
{"titre": "", "lien": "", "date_video": "AAAA-MM-JJ", "intervenants": [{"nom": "", "statut": ""}], "auteurs_support": [{"nom": "", "statut": ""}], "organisme": "",
 "diplome": "", "annee_etude": "", "annee_universitaire": "", "semestre": "", "ue_numero": "", "ue_nom": "",
 "type": "CM, conférence, formation...", "numero": "", "ressource": "nom et version", "accord": "", "partage": "", "realise_par": "", "modele": "large-v3-turbo", "niveau": 3,
 "perimetre": "", "exports": {"pdf": "oui", "racine": ""}}
```

`modele` : `"large-v3-turbo"` ou `"large-v3"`. `niveau` : `1`, `2` ou `3`, le niveau de relecture (`etapes/2b-mener-la-relecture.md`) ; absent à la création, `3`. Toute autre valeur est refusée. `perimetre` : le grand ensemble où se range le cours, « IFSI » par exemple, premier mot de ses noms de fichiers ; absent, `creer` note celui de la règle d'`emplacements`, s'il n'y en a qu'une à en avoir un, et refuse s'il y en a plusieurs : le demander à la personne. `exports` : ce que la personne veut en sortie, noté à part (`references/formats/exports-json.md`). Omettre les champs vides. `fichier` remplace `lien` pour un fichier local. `profil` : le nom d'un dossier de `<skill>/regles/`, les règles suivies pour écrire ce cours ; absent, `cours-ifsi`. Un nom inconnu est refusé. `0-suivre-cours.py completer <cours>` ajoute ou corrige ensuite.

`intervenants` (qui parle) et `auteurs_support` (qui a fait les diapos) : des listes, même pour une seule personne. `nom` : prénom et nom, sans titre. `statut` : `"Dr"`, `"Pr"`, `"IDE"`, `"MCU-PH"`, `"cadre de santé"`..., tel que le support ou la personne le donne, omis s'il est inconnu, jamais deviné. Plusieurs statuts affichés : garder `Dr` ou `Pr`. `Dr` et `Pr` s'affichent devant le nom, le reste entre parenthèses. Un remplaçant est l'intervenant ; la personne nommée sur la diapo reste auteur du support. Un simple texte est refusé.

Champs écrits par `2a-repartir-cours.py` seulement, jamais à la main (`references/repartir-les-cours.md`) :

- `contenu_verifie` : `true` une fois le contenu comparé au titre. Sans lui, pas de rédaction.
- `extraits` : dans un cours recomposé, les vidéos d'où il vient, avec leur début et leur fin en secondes. Affiché dans le texte, le résumé et le PDF sous « Vidéos d'origine ».
- `repartie_dans` : dans une vidéo répartie, les identifiants des cours qui en sont tirés.

Champs remplis plus tard : `duree`, en secondes, par la récupération ; `redaction_modele`, `redaction_effort`, `relecture_modele`, `resume_modele` et `manques` (`etapes/2b-mener-la-relecture.md`), `relecture_humaine` (`etapes/2c-trancher-les-points.md`). `reecoute_a_faire` : `true` tant que la seconde écoute par Whisper est reportée, `false` une fois faite (« Enquêter », `etapes/2b-mener-la-relecture.md`) ; absent, rien n'est reporté.
