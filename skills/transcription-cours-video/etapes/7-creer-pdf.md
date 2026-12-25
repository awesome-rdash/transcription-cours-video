# 7. Faire le PDF, s'il est voulu

L'utilisateur peut aussi le demander plus tard : poser alors la question 8 de `references/questions.md`, puis faire l'étape 6 (`etapes/6-trancher.md`).

Le script lit `pivot.json` seul. Il refuse s'il manque, si un point reste à trancher, ou si des textes ou des réponses de la page d'écoute n'étaient pas reportés à l'assemblage : lancer `reprendre` (6b, `etapes/6-trancher.md`), puis `assembler`. Un lot, une décision ou une information changés depuis l'assemblage n'y sont pas : relancer `assembler` d'abord.

```
<py> <skill>/scripts/7-creer-pdf.py <cours>
```

Il range le PDF dans le dossier d'export du cours, avec les autres fichiers exportés (`references/formats/dossier-d-export.md`), et affiche ce dossier. L'ancien PDF est remplacé.

Regarder les deux premières pages du PDF, une page avec un encadré, et la notice en dernière page. Elle dit comment le document a été fait et se remplit seule.

**Mot de passe**, avec `"pdf": "protégé"` dans les exports voulus (ou `--proteger`) :

- le script ouvre une fenêtre où l'utilisateur tape lui-même le mot de passe : le prévenir avant de lancer ;
- ne jamais demander, lire ni transmettre ce mot de passe dans la conversation ;
- dire que les `.md` et les images restent lisibles sans mot de passe, et qu'un mot de passe perdu ne se retrouve pas, mais que le PDF peut être refait.

**Cours rédigé avant la mise en valeur** (ni gras ni encadrés) : si la personne refait son PDF, proposer de l'ajouter dans les `NN.redige.md` et `NN.resume.md` d'après `<regles>/2a-rediger-3-mettre-en-valeur.md`, sans changer un mot, puis relancer `assembler` et `7-creer-pdf.py`.

**Points tranchés avant l'encadré Écart** : `controler` les liste sous « source citée sans « ecart_source » ». Proposer à la personne de remplir ce champ et d'ajouter les encadrés, d'après `references/formats/corrections-jsonl.md` et `references/formats/texte-de-travail.md`. Ses décisions ne changent pas.
