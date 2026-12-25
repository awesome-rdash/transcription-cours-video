# Panopto

**Liste** : la page d'un dossier (`/Panopto/Pages/Sessions/List.aspx#folderID=...`) affiche titres, dates et durées. Faire défiler jusqu'au bout, lire le tableau, garder pour chaque vidéo le lien `/Panopto/Pages/Viewer.aspx?id=<identifiant>`.

**Durées et dates de plusieurs vidéos** : pour chaque identifiant, `POST /Panopto/Pages/Viewer/DeliveryInfo.aspx` avec `deliveryId`, `isEmbed=false`, `responseType=json`, depuis une page Panopto ouverte. Ne renvoyer que `Delivery.SessionName`, `Duration` et `SessionStartTime` (secondes depuis 1601), jamais `Streams` en entier.

**Ce que montre chaque vidéo**, par la même requête : dans `Delivery.Timestamps`, la minute (`Time`, en secondes) et le titre (`Caption`) des diapos. Renvoyer les trois premiers titres, les trois derniers et un tous les quarts d'heure : assez pour voir un titre de vidéo faux (`etapes/0-preparer-le-cours.md`). Peu ou pas de titres ne prouve rien.

**Une vidéo** :

1. Ouvrir sa page (depuis Moodle si elle y est), mettre la lecture en pause.
2. Exécuter `scripts/phase1/recuperation/copier_page_panopto.js` dans la page. Il ajoute un bouton et renvoie titre, date, durée et nombre de diapos. `accès refusé` : repasser par Moodle, sinon le dire à l'utilisateur.
3. Cliquer sur le bouton ; il affiche « Copié ». « Échec » : la page n'avait pas le focus, demander à l'utilisateur de cliquer lui-même.
4. Récupérer le tout, puis les images :

```
<py> <skill>/scripts/1-recuperer-video.py page <cours>
<py> <skill>/scripts/1-extraire-diapos.py horodatages <cours>
```

`page` prend l'audio, la vidéo des diapos et leur texte, puis vide le presse-papiers (ce qu'il faut signaler sur son historique : `references/plateformes/presse-papiers.md`). `horodatages` cale les images sur l'audio, même si l'enregistrement a été monté, et fond les animations d'une même diapo. Sans horodatage : `1-extraire-diapos.py detecter <cours>`.
