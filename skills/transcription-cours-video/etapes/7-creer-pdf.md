# 7. Faire le PDF, s'il est voulu

L'utilisateur peut aussi le demander plus tard : poser alors la question 8 de `references/questions.md`, puis faire l'étape 6 (`etapes/6-trancher.md`).

```
<py> <skill>/scripts/7-creer-pdf.py <cours> --definitif      # sans --definitif : provisoire s'il reste quelque chose à faire
```

- **`--definitif`**, chaque fois que la personne veut la version finale. Le script refuse alors s'il reste un point à trancher, des retours pas reportés, une écoute prévue et pas finie ou une seconde écoute à faire, et dit lesquels : revenir à `etapes/6-trancher.md`.
- **Sans `--definitif`**, un cours qui n'est pas fini donne un PDF « (provisoire) ». Seulement si la personne le demande, en lui disant ce qui reste (`etat.raisons`, dans `pivot.json`). Le PDF définitif le remplacera.
- **« le cours a changé depuis son assemblage »**, dans les deux cas : le script lit `pivot.json` seul, et un lot, une décision, une information ou un retour de la page d'écoute est plus récent. Des retours de la page : lancer `reprendre` (6b, `etapes/6-trancher.md`) et les intégrer. Puis relancer `assembler`. Écouter sans rien écrire n'arrête rien.

Il range le PDF dans le dossier d'export du cours, avec les autres fichiers exportés (`references/formats/dossier-d-export.md`), et affiche ce dossier. L'ancien PDF est remplacé.

Regarder les deux premières pages du PDF, une page avec un encadré, et la notice en dernière page. Elle dit comment le document a été fait et se remplit seule. Dans un PDF provisoire, vérifier que la page de garde, la fiche technique et le bas des pages le disent.

**Mot de passe**, avec `"pdf": "protégé"` dans les exports voulus (ou `--proteger`) :

- le script ouvre une fenêtre où l'utilisateur tape lui-même le mot de passe : le prévenir avant de lancer ;
- ne jamais demander, lire ni transmettre ce mot de passe dans la conversation ;
- dire que les `.md` et les images restent lisibles sans mot de passe, et qu'un mot de passe perdu ne se retrouve pas, mais que le PDF peut être refait.

**Cours rédigé avant la mise en valeur** (ni gras ni encadrés) : si la personne refait son PDF, proposer de l'ajouter dans les `NN.redige.md` et `NN.resume.md` d'après `<regles>/2a-rediger-3-mettre-en-valeur.md`, sans changer un mot, puis relancer `assembler` et `7-creer-pdf.py`.

**Points tranchés avant l'encadré Écart** : `controler` les liste sous « source citée sans « ecart_source » ». Proposer à la personne de remplir ce champ et d'ajouter les encadrés, d'après `references/formats/corrections-jsonl.md` et `references/formats/texte-de-travail.md`. Ses décisions ne changent pas.
