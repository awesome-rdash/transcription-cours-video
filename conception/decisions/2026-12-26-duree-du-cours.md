# La durée affichée est celle du cours, pas de la vidéo (26 décembre 2026)

Demandé par la personne : les enregistrements commencent souvent plusieurs minutes avant le cours et finissent après.

- **De la première à la dernière parole.** Les blancs du début et de la fin ne comptent pas, les pauses au milieu comptent.
- **Une prise de parole de moins de 100 mots, isolée par 30 s de blanc avant ou après le cours, ne compte pas** : essai de micro, mot isolé à 0:00, phrase inventée par la reconnaissance vocale sur un silence. Seuils réglés sur les cours déjà transcrits (« Médicaments de l'urgence » : un mot à 0:01, le cours à 7:35). Contrepartie : une dernière question très courte, loin après la fin, n'est pas comptée.
- **Calculée à partir de `travail/segments.jsonl` par `texte_de_travail/calculer_duree_du_cours.py`**, jamais enregistrée dans `fiche.json` : `duree` y reste celle de l'enregistrement, dont l'extraction des diapos et la répartition ont besoin.
- **Affichée** sur la page de garde, en tête de `transcription-brute.md`, et dans `cours.duree_du_cours` de `pivot.json`. Une clé de plus : changer le sens de `duree` aurait demandé un nouveau format, et cassé le site. Les tableaux de vidéos à transcrire gardent la durée de la vidéo : rien n'est encore transcrit.
- L'audio n'est pas coupé et les heures ne changent pas.
