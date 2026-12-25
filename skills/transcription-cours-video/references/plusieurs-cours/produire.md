# Exporter un cours

Le texte est relu, intégré et assemblé. Ne changer aucun texte.

« Version » dit `définitive` : lancer chaque script avec `--definitif`. `provisoire` : sans, même s'il reste des points.

1. `<py> <skill>/scripts/0-suivre-cours.py montrer <cours>` affiche les exports voulus. Selon `pdf` :
   - `oui` : suivre `etapes/7-creer-pdf.md`, regarder les pages qu'il indique. Ce script écrit aussi le dossier d'export ;
   - `protégé` : seule la personne tape le mot de passe. Ne pas lancer le PDF, écrire le dossier d'export selon `etapes/8-livrer.md`, ne pas livrer, et rendre `mot de passe à taper` ;
   - absent : écrire le dossier d'export, selon `etapes/8-livrer.md`.
2. Dossier final donné : livrer, selon `etapes/8-livrer.md`, sans `nettoyer`. Avec `--pdf-seul` et sans PDF voulu : ne rien livrer et le signaler. Le script refuse d'écraser une copie : ne rien supprimer, le signaler.

Un script refuse : s'arrêter, sans le contourner, et mettre son message dans `raison`. `etat` est alors `à trancher` s'il dit que le cours est encore provisoire ou qu'il a changé depuis son assemblage, sinon `échec`.

Rendre `export`, le dossier d'export, `pdf`, le chemin du PDF, et `livre`, celui de la copie livrée. Vide pour ce qui n'a pas été fait, avec la raison dans `signaler`.
