# Le rangement d'un cours, et la migration des anciens (25 décembre 2026)

## Pourquoi

Tout était dans `travail/` : ce qui vient de la plateforme, ce que la rédaction écrit, la fiche du cours. Une trentaine de fichiers écrivaient ces chemins en dur, et l'étape 2 lisait les lots de l'étape 4. Les fichiers donnés par la personne n'étaient pas gardés : seulement leur texte ou leurs images.

## Ce qui a été décidé

- **`fiche.json`** à la racine, **`sources/`** pour ce que les étapes 1 et 2 récupèrent, **`travail/`** pour la transcription, la rédaction et la relecture.
- **Un seul module connaît ces chemins**, `dossier_du_cours/chemins_du_cours.py` ; un test refuse un chemin écrit ailleurs.
- **Aucune double lecture.** Un ancien cours est refusé partout, avec ce qu'il faut lancer. Lire les deux rangements aurait laissé deux chemins dans chaque module, pour toujours. La liste des cours refuse aussi : « pas encore fait » ferait créer un second dossier.
- **Les fichiers reçus sont gardés** par un lien physique, sinon par une copie. Un même nom n'écrase jamais.
- **Des sous-titres importés sont une source.** L'étape 1 les écrit dans `sources/`, l'étape 3 en fait la transcription.
- **`niveau` et `perimetre` sont écrits à la création.** Une fiche sans niveau est refusée : la valeur d'office cachait un oubli.
- **La migration ne touche que les cours du registre, ou nommés.** Des sauvegardes ressemblent à des cours : elles sont listées, pas migrées.

## Comment la migration protège les cours, qui ne sont pas sous git

- `simuler` n'écrit rien. Un conflit arrête tout le cours avant la première écriture.
- Les `.json`, `.jsonl` et `.md` sont copiés d'abord, et relus, dans `~/.transcription-cours-video/migrations/`. L'audio, la vidéo et les images ne sont que renommés.
- `migration.json`, dans le cours, liste les opérations et tous les fichiers d'avant, avec leur taille et leur date. Il est écrit avant la première opération ; `fiche.json` est écrite en dernier. Tant qu'elle manque, tous les scripts refusent le cours.
- Chaque opération se refait sans dommage et se défait : `appliquer` reprend et `annuler` marche après une coupure n'importe où. Les tests coupent avant et après chaque geste sur le disque.
- `annuler` refuse si un fichier a changé depuis. Forcé, il garde les versions changées.
- L'outil refuse de démarrer si un script du skill tourne, d'après la liste des processus : le verrou de la transcription ne voit ni la page d'écoute ni une version installée ailleurs.

## Ce qui a été écarté

- Deviner un support d'après un nom proche : il est listé, avec où il a été cherché.
- Sauvegarder l'audio et la vidéo : des centaines de Go, pour des fichiers qui ne sont que renommés.
- Vérifier seulement le nombre et la taille des fichiers : `verifier` compare chaque fichier, son contenu ou sa date.

## Ce qui reste ouvert

- L'outil quitte le skill quand il n'y a plus d'ancien cours : une décision le dira.
- `annuler` ne remet pas une image, un son ou une vidéo modifiés ou supprimés après la migration : ils n'ont pas de copie.
