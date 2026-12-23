# Qui fait quoi, de la rédaction au PDF (23 décembre 2026)

Version 0.3.0. Changement de comportement : les rôles entre la rédaction et le PDF.

## Pourquoi

Le rédacteur écrivait le texte et le résumé d'un même geste, avant toute relecture : le résumé reprenait les fautes que la relecture corrigeait ensuite dans le texte, et dérivait (voir `2026-12-23-style-polycopie.md`, leçon 6). Le relecteur Opus rendait une liste, que l'agent principal corrigeait lui-même. Après les retours de la personne, l'agent principal examinait, reportait, cherchait la même erreur ailleurs et mettait tout en accord, seul.

## Ce qui a été décidé

| Étape | Qui | Fait |
|---|---|---|
| 3 | Whisper | transcription brute, inchangée |
| 4 | Sonnet, un sous-agent par lot | texte rédigé, points douteux marqués. Plus de résumé |
| 5a | Opus, qui n'a pas rédigé | relit contre la transcription, les diapos et les sources ; corrige lui-même les fautes de rédaction ; prépare les points à trancher |
| 5b | agent principal | sources externes, deuxième lecture : inchangé |
| 5c | un Opus, puis un autre | écrit le résumé d'après le texte corrigé ; un Opus qui ne l'a pas écrit le relit contre le texte et le corrige |
| 6a | la personne | écoute et tranche, dans la page d'écoute |
| 6b | Opus | intègre ses retours dans le texte et le résumé, sans rien modifier d'autre |
| 6c | Opus, puis agent principal | relit les résumés modifiés ; contrôle chaque point modifié, puis `controler` et `assembler` |

Règles :

- C'est la personne qui tranche. Un Opus corrige une faute de rédaction, jamais un doute de fond.
- Un écart de fond découvert après la relecture humaine est une nouvelle question pour la personne, jamais une correction directe.
- Les mots de la personne font foi : pas de reformulation.
- Après la relecture humaine, même une faute de rédaction remarquée hors de ses retours ne se corrige pas d'office : elle lui est soumise. Seule exception : remettre le résumé en accord avec le texte.
- Ce qu'elle a décidé fait foi aussi pour le relecteur d'un cours réécrit (`references/reecrire-un-cours.md`).
- Le résumé est relu par une IA. Sa relecture humaine est facultative : il n'est pas dans la page d'écoute, la personne peut lire `resume.md` et dire ses corrections dans la conversation.
- « Relecture complète par Opus, toujours » reste une règle jamais négociable, avec son refus dans `scripts/cours/verrous.py`.
- Un rôle, une consigne : les sous-agents ne voient pas `SKILL.md`. Quatre fichiers distincts dans `references/` : `relecture-complete.md`, `ecrire-le-resume.md`, `relire-le-resume.md`, `integrer-les-retours.md`.

## Ce qui disparaît

- La relecture Opus du texte des lots modifiés, après les retours (ancien 6b, point 5). À sa place : le contrôle de chaque point modifié par l'agent principal, et la relecture des seuls résumés modifiés.
- `references/redaction/4-resumer.md` : le résumé sort de la consigne du rédacteur, qui tient en cinq fichiers. `5-se-relire.md` devient `4-se-relire.md`.

## Sans Opus, sans relecture humaine

- Sans Opus : relecture complète notée « aucune », dix passages au hasard, dit dans le bilan (inchangé) ; résumé écrit par un sous-agent Sonnet et relu par un autre sous-agent ; retours intégrés par l'agent principal, avec la même consigne.
- Sans sous-agent du tout : l'agent principal fait chaque rôle avec sa consigne, et dit dans le bilan que le résumé n'a pas eu de relecteur distinct.
- Sans PDF, points laissés ouverts : ni 6b ni 6c, les marques `⚠` restent dans le texte et le résumé.
- Avec PDF, sans point ni écoute : directement l'étape 7.

## Dans le code

- Nouveau champ `resume_modele` dans `infos.json`, affiché dans la fiche technique du PDF.
- `scripts/pdf/etapes.py` : le « qui fait quoi » des étapes 4 à 6 de la notice.
- `assembler` dit à quelle étape le résumé s'écrit quand il manque.
- Aucun nouveau refus. Les contrôles de `scripts/redaction/controles/` ne lisent pas le résumé : ils tournent avant qu'il existe.

## Ce qui reste ouvert

- Rien de mécanique ne prouve que l'Opus de 6b n'a rien modifié d'autre : seule sa liste le dit, et l'agent principal la vérifie.
- Aucun contrôle mécanique du résumé (marques `⚠`, signe ❓).
- La fiche technique ne dit pas quel modèle a relu le résumé ni lequel a intégré les retours.
- Un cours réécrit (`references/reecrire-un-cours.md`) perd les corrections que la personne aurait demandées dans l'ancien résumé.
- Une transcription réelle de bout en bout, sur une vidéo courte, par un agent de génération qui suit ce déroulé.
