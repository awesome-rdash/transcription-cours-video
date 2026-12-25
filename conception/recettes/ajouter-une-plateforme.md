# Ajouter une plateforme

1. `<skill>/references/plateformes/<plateforme>.md` : comment lister les vidéos et trouver le flux, pas à pas.
2. La citer là où l'agent choisit sa plateforme : la liste en tête de `<skill>/references/plateformes/regles-communes.md`.
3. Du code seulement si la plateforme le demande : `<skill>/scripts/phase1/recuperation/<plateforme>.py`, et sa commande dans `1-recuperer-video.py`.
4. Un script exécuté dans la page de la plateforme va à côté : `phase1/recuperation/<plateforme>.js`.

Ce qui vaut pour toutes est dans `references/plateformes/regles-communes.md` et ne se répète pas. À respecter dans le code :

- l'adresse directe d'un flux n'est écrite dans aucun fichier ni argument ; elle arrive par l'entrée standard ou le presse-papiers ;
- ni mot de passe, ni cookie, ni jeton ; ni DRM ni contrôle d'accès contourné.
