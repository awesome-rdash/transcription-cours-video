# 7. Faire le PDF, s'il est voulu

L'utilisateur peut aussi le demander plus tard : poser alors la question 8 de `references/questions.md`, puis faire l'étape 6 (`etapes/6-trancher.md`).

Le script refuse tant que des textes ou des réponses de la page d'écoute n'ont pas été reportés : lancer `reprendre` (6b, `etapes/6-trancher.md`). `livrer` aussi.

```
<py> <skill>/scripts/7-creer-pdf.py <cours>
```

Regarder la page de garde, la fiche technique (après le résumé), une page avec un encadré, et la notice en dernière page. Elle dit comment le document a été fait et se remplit seule.

**Mot de passe**, avec `"pdf": "protégé"` (ou `--proteger`) :

- le script ouvre une fenêtre où l'utilisateur tape lui-même le mot de passe : le prévenir avant de lancer ;
- ne jamais demander, lire ni transmettre ce mot de passe dans la conversation ;
- dire que les `.md` et les images restent lisibles sans mot de passe, et qu'un mot de passe perdu ne se retrouve pas, mais que le PDF peut être refait.

**Cours rédigé avant la mise en valeur** (ni gras ni encadrés) : si la personne refait son PDF, proposer de l'ajouter dans les `NN.redige.md` et `NN.resume.md` d'après `references/redaction/3-mettre-en-valeur.md`, sans changer un mot, puis relancer `7-creer-pdf.py`.

**Points tranchés avant l'encadré Écart** : `controler` les liste sous « source citée sans « ecart_source » ». Proposer à la personne de remplir ce champ et d'ajouter les encadrés, d'après `references/formats/corrections-jsonl.md` et `references/redaction/3-mettre-en-valeur.md`. Ses décisions ne changent pas.
