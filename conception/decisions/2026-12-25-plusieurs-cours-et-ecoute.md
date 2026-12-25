# Plusieurs cours à la fois, et l'écoute sans Claude (25 décembre 2026)

Version 0.5.0.

## Pourquoi

- Avec `texte.js` et `resume.js`, l'agent principal est encore réveillé plusieurs fois par cours : découpage, enquête, assemblage. Sur un semestre entier, il relit chaque fois toute sa conversation. Un script écrit à la main pour un semestre avait montré qu'un seul lancement par cours suffit.
- La page d'écoute ne vivait que le temps de la commande lancée par Claude, à une adresse différente à chaque fois. Une fois Claude fermé, la personne ne pouvait plus continuer.

## Ce qui a été décidé

- **`workflows/plusieurs-cours.js`** : étapes 4 et 5 de chaque cours, jusqu'à l'assemblage. Il lance `texte.js` et `resume.js` tels quels, et ajoute trois agents Sonnet (préparer, enquêter, finir), car un workflow n'a pas de shell. Un cours en échec n'arrête pas les autres, et relancer ne refait pas ce qui est fini.
- **Sans relecture complète par Opus, le cours s'arrête** : ni enquête, ni résumé, ni assemblage.
- **`relecture_modele` s'écrit en fin d'enquête** dans ce workflow : il sert de point de reprise.
- **Dix cours par lancement**, après un premier sur un seul pour mesurer ce qu'il consomme.
- **Efforts fixés dans les workflows** : Sonnet `high`, Opus `medium`, ceux du semestre déjà fait. Sans cela, ils suivaient la session.
- **Une seule transcription à la fois** : `3-transcrire-audio.py` attend son tour (`transcription/tour.py`), car plusieurs cours demandent leur deuxième lecture en même temps.
- **Une page qui liste tous les cours**, à une adresse fixe, ouverte par un raccourci du Bureau. Rien ne tourne quand elle est fermée : ni service, ni démarrage automatique.
- **« J'ai fini » ne lance pas Claude.** C'est la personne qui dit « reprends les cours écoutés ».
- **`workflows/reprise.js`** : 6b, 6c, puis PDF et livraison. La règle « pas de workflow aux étapes 6 à 8 » (`2026-12-24-workflows.md`) ne vaut plus que là où la personne décide : le workflow s'arrête à la première question, et devant un mot de passe. `nettoyer`, qui supprime, reste à l'agent principal.
- **`travail/retours.md`** garde les retours reportés et pas encore intégrés : une reprise coupée ne les perd pas.
- **« Plusieurs cours » et non « lot »** : un lot est déjà un morceau de cours.

## Essayé

Sur des copies de dix minutes de cours, sans deuxième lecture par Whisper :

- `plusieurs-cours.js`, un cours vierge d'un seul lot : 7 agents, 4 min 38 s, 577 000 tokens, un seul retour à l'agent principal. L'essai a montré que la mention « : diapos 1 à 6 » des grandes parties pouvait finir dans les titres du texte : la consigne de `texte.js` l'exclut maintenant.
- `reprise.js` : au premier lancement, arrêt avant le PDF sur deux questions justifiées (2 agents, 186 000 tokens). Au second, avec les réponses, PDF et livraison (3 agents, 269 000 tokens).
- La liste des cours, dans un navigateur : serveur coupé pendant une écoute, relancé, la réponse donnée entre-temps est enregistrée et l'avancement retrouvé. L'autre cours n'est pas touché.

## Ce qui reste ouvert

- Pas essayé : dix cours à la fois, un cours entier, la deuxième lecture lancée par plusieurs cours en même temps, un cours avec sources externes, le raccourci double-cliqué par la personne.
- Une réponse retirée ensuite dans la conversation reste affichée dans `corrections.md`, car une `decision` ne se change pas.
- L'adresse de la page est fixe : un autre programme qui prend ce port l'empêche de s'ouvrir, et le script le dit.
- Le raccourci vise le skill là où il est : après un déplacement, relancer `raccourci`.
