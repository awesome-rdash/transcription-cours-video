# 0. Préparer le cours

## Regarder la source

Sans rien télécharger. Demander d'abord la source si elle manque : fichier, page de cours, vidéo ou playlist. Lire `references/plateformes/regles-communes.md` pour toute source en ligne, puis le fichier de sa plateforme, qu'il indique. Puis obtenir la liste avec l'état de chaque vidéo :

```
<py> <skill>/scripts/1-recuperer-video.py lister <playlist YouTube | dossier> | <py> <skill>/scripts/0-suivre-cours.py lister
```

Pour une plateforme lue dans le navigateur, donner à `0-suivre-cours.py lister` un tableau JSON `[{"titre", "date", "duree" (secondes), "lien"}]` sur l'entrée standard. Recopier le tableau obtenu dans la réponse : ✅ fait, 🟠 commencé, 🔴 pas encore fait.

**Le titre affiché peut être faux** : après un changement d'emploi du temps, une vidéo peut contenir un autre cours, ou la fin de l'un et le début du suivant. Quand la plateforme donne les titres des diapos sans rien télécharger (`references/plateformes/panopto.md`), les comparer aux titres des vidéos, voisines comprises, et marquer ⚠ dans le tableau ce qui ne correspond pas. Ce n'est qu'une alerte : la répartition se décide une fois les vidéos transcrites (`etapes/2a-repartir-les-videos.md`).

Relever au passage ce que la page et la première page de la ressource disent de l'intervenant, de l'organisme et du cours, et si des sous-titres existent : autant de questions en moins.

## Tout demander en un seul bloc

La personne répond une fois, puis laisse tourner : une question oubliée ici l'interrompra plus tard. Poser donc **toutes** les questions dans un même message numéroté, avant tout téléchargement, sans celles dont la réponse est déjà dite, lue dans la source ou dans les réglages. Proposer pour chacune une réponse par défaut, pour qu'on puisse répondre « ok » ou « 3 : non ». Droits et choix des vidéos n'ont pas de défaut.

Les onze questions, avec leurs réponses par défaut et ce qu'il faut expliquer, sont dans `references/questions-de-depart.md`, et dans `references/questions-des-exports.md` pour ce qu'elle veut en sortie : les lire en entier avant de les poser.

**Ne rien télécharger avant la réponse.** Ensuite, ne redemander que ce qu'on ne pouvait pas savoir avant : le feu vert après l'extrait (`etapes/2a-transcrire-l-audio.md`), et sa propre relecture (`etapes/2c-trancher-les-points.md`).
