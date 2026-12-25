# Ajouter un profil de règles

Un profil dit ce qu'est un bon texte pour un genre de contenu : cours, conférence, formation aux premiers secours. Il tient dans un dossier, `<skill>/regles/<profil>/`. Aucun script ne change, sauf pour une donnée que `profil.json` n'a pas encore.

Un profil de plus se justifie par des règles différentes, pas par un sujet différent : le vocabulaire et les sources d'un sujet viennent du cours et des réglages de la personne.

1. **Les consignes** : les mêmes noms de fichiers que dans `regles/cours-ifsi/`, sans en oublier un. Les étapes et les workflows les appellent par `<regles>`. `tests/test_depot.py` vérifie les rôles et chaque fichier cité.
2. **`profil.json`** : les mêmes clés que `regles/cours-ifsi/profil.json`. `encadres` : `ajouter-un-encadre.md`, sans Écart ni 🗣, que le moteur ajoute. Un `genre` qui existe déjà évite une icône et une couleur de plus.
3. **La question.** Avec un seul profil, elle n'est pas posée. Avec deux, l'ajouter à `<skill>/references/questions-de-depart.md` (`ajouter-une-question.md`), en proposant une réponse d'après le contenu. Elle va dans `profil`, à ajouter au modèle JSON de `<skill>/references/formats/fiche-du-cours.md`. Sans réponse : `cours-ifsi`, fixé par `scripts/dossier_du_cours/dossier_des_regles.py`.
4. **Les workflows** reçoivent un seul `regles` par lancement : ne pas y mêler des cours de deux profils. Le dire là où leurs `args` sont décrits (`<skill>/references/plusieurs-cours.md`, `<skill>/references/repartir-les-cours.md`, `<skill>/references/ecouter-sans-claude.md`, `<skill>/etapes/3-exporter-le-cours.md`).
5. **`docs/generer.py`** ne montre que les encadrés de `cours-ifsi` : décider s'il doit montrer les autres.
6. **Essayer** un lot avec de vrais agents, rédigé puis relu : les tests ne disent pas si une consigne est comprise.
7. Une décision datée dans `conception/decisions/`, et `README.md`.

Une règle commune à deux profils reste écrite dans chacun : un sous-agent ne lit que son dossier. Si elle doit être la même partout, elle est du moteur : `references/formats/texte-de-travail.md`.
