# 8. Livrer et faire le bilan

Copier les fichiers finaux, avec ou sans PDF, sauf si les deux emplacements sont le même :

```
<py> <skill>/scripts/8-livrer-fichiers.py livrer <cours> <dossier final>      # --pdf-seul : seulement le PDF
```

- Il range les fichiers dans `<dossier final>/<cours>/` (`references/formats/dossier-du-cours.md`).
- Le relancer après toute modification du texte ou du PDF.
- Le PDF livré porte un nom lisible, tiré des informations du cours : `S3 - UE 2.11 - CM 4 - Médicaments du tube digestif.pdf`. Ce qui est inconnu disparaît (`Titre.pdf` pour une conférence). S'il change, l'ancienne copie livrée au même endroit est remplacée.
- Emplacements identiques et PDF fait : `livrer <cours> <cours> --pdf-seul` pose la copie bien nommée à côté de `document.pdf`.
- PDF protégé : rappeler que le texte rédigé et le résumé copiés à côté se lisent sans mot de passe, et proposer `--pdf-seul`.

Puis, si l'utilisateur a choisi de ne pas garder la vidéo : `8-livrer-fichiers.py nettoyer <cours>`. Il ne touche pas à l'audio, à ne jamais supprimer. Pour un cours recomposé (`references/repartir-les-cours.md`), la vidéo est dans les dossiers d'origine : le lancer sur chacun d'eux, une fois livrés tous les cours qui en sont tirés. Ces dossiers restent en place, sinon leurs vidéos ne sont plus reconnues comme faites.

**Bilan** : les deux emplacements, les fichiers, la relecture humaine (absente, partielle ou complète), le nombre de corrections, les décisions prises, les doutes maintenus, les points vérifiés dans une source et ceux où rien n'a été trouvé, les sources à approuver (`<regles>/2b-verifier-dans-des-sources.md`), les passages fidèles au cours mais signalés comme discutables (5c, `etapes/5-relire.md`), ce qui manque ou n'a pas pu être vérifié.

Ces documents contiennent le travail d'un tiers : ne pas les commiter, les publier ni les envoyer sans demande expresse de l'utilisateur et sans rappeler les conditions notées.
