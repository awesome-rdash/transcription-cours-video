# Ajouter une source

Une source est ce dont un cours part : une plateforme, un fichier, un enregistrement fait soi-même. Elle est prise en charge quand la phase 1 écrit les fichiers de `<skill>/references/formats/sources-du-cours.md`. Seul l'audio y est obligatoire. Aucun fichier des phases 2 et 3 ne change : si l'un d'eux doit changer, le contrat manque de quelque chose, et c'est lui qu'il faut compléter d'abord.

Un enregistrement fait soi-même, est déjà pris en charge, mais n'a pas été essayé de bout en bout : `1-recuperer-video.py` prend un fichier, et un cours sans diapo est coupé en parties. Un support ne se pose, par `1-analyser-support.py`, que s'il y a des images de diapo, donc une vidéo. Sans elle, il se donne à `1-lire-documents.py`, comme un document.

## Une plateforme

1. `<skill>/references/plateformes/<plateforme>.md` : comment lister les vidéos et trouver le flux, pas à pas.
2. La citer là où l'agent choisit sa plateforme : la liste en tête de `<skill>/references/plateformes/regles-communes.md`.
3. Du code seulement si la plateforme le demande, dans `<skill>/scripts/phase1/recuperation/` : `lire_page_<plateforme>.py`, ou `acces_<plateforme>.py`. L'aiguillage est dans `lister_videos.py`, `recuperer_piste.py` et `lire_sous_titres.py`, la commande dans `1-recuperer-video.py`.
4. Un script exécuté dans la page de la plateforme va à côté : `copier_page_<plateforme>.js`.
5. **Reconnaître la même vidéo d'une fois à l'autre** : `identifiant`, dans `<skill>/scripts/dossier_du_cours/registre_des_cours.py`. Sans l'identifiant de la plateforme, c'est l'empreinte du lien, et le même cours sous un autre lien passe pour nouveau.
6. Un test dans `tests/test_phase1_recuperation.py`, sans réseau.
7. Là où les consignes nomment une plateforme : `<skill>/etapes/1-recuperer-les-sources.md`, `<skill>/references/questions-de-depart.md`, la description de `<skill>/SKILL.md` et la ligne « Sources » de `README.md`.

Ce qui vaut pour toutes est dans `references/plateformes/regles-communes.md` et ne se répète pas. À respecter dans le code :

- l'adresse directe d'un flux n'est écrite dans aucun fichier ni argument ; elle arrive par l'entrée standard ou le presse-papiers ;
- ni mot de passe, ni cookie, ni jeton ; ni DRM ni contrôle d'accès contourné.

## Un nouveau type de fichier reçu

1. Le texte d'un document : `phase1/recuperation/extraire_texte_documents.py`. Un support projeté : `phase1/support/ouvrir_pages_support.py`.
2. Garder l'original, par `sources_du_cours/garder_fichier_origine.py`.
3. Un fichier de plus dans `sources/` : `sources-du-cours.md`, puis `dossier_du_cours/chemins_du_cours.py`. S'il doit sortir : le pivot et le dossier d'export (`ajouter-un-champ.md`, `ajouter-un-export.md`).
