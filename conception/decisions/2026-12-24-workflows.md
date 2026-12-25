# Des workflows pour la rédaction et le résumé (24 décembre 2026)

Version 0.4.0. Les rôles de `2026-12-23-roles-de-la-redaction-au-pdf.md` ne changent pas : c'est la façon de lancer les agents qui change.

## Pourquoi

L'agent principal lançait chaque sous-agent, attendait son retour et lançait le suivant. Chaque retour le réveillait et lui faisait relire toute sa conversation, pour une décision qui ne demande pas de modèle. Le choix du modèle et la relecture par Opus tenaient à une phrase de consigne.

## Ce qui a été décidé

| Workflow | Étapes | Agents, pour N lots |
|---|---|---|
| `workflows/texte.js` | 4 et 5a | N Sonnet, puis un Opus pour trois lots |
| `workflows/resume.js` | 5c, points 1 et 2 | un Opus pour trois lots, puis un autre qui relit |

- **Deux workflows et non un seul** : l'enquête (5b) passe entre les deux. Elle lance des scripts, cherche sur internet et peut ajouter des doutes au texte, que le résumé doit suivre.
- **Pas de workflow aux étapes 6 à 8** : la personne y décide, et un workflow ne peut rien lui demander. En 6b et 6c il n'y a qu'un agent à la fois.
- **Les groupes de trois lots avancent seuls** : un groupe est relu dès qu'il est rédigé.
- **Une relecture faite par un autre modèle qu'Opus ne compte pas** : le script lit le modèle que l'agent déclare et rend les lots dans `a_relire`.
- **`controler` tourne une fois, après la relecture**, au lieu d'avant et après : le script n'a pas de shell, et le relecteur compare déjà les chiffres.
- **La limite de trois rédacteurs à la fois ne vaut plus avec le workflow** : Claude Code fixe la sienne.
- **Lancement par `scriptPath`**, dans le dossier du skill, et non par un dossier `workflows/` de plugin : l'installation par lien (`installer.ps1`) ne passe pas par le plugin.
- **Les sous-agents restent la voie de repli** : les workflows peuvent être absents ou désactivés.
- **La réécriture d'un cours garde les sous-agents** à l'étape 4 : elle donne l'ancien texte au rédacteur et s'arrête entre la rédaction et la relecture.

## Essayé

Dix minutes de cours, découpées exprès en quatre lots, script et dossier du cours hors du dossier de travail, en mode d'autorisation « auto » :

- `texte.js` : 6 agents, 1 min 55 s, 474 000 tokens. Aucun lot à refaire. Les relecteurs ont corrigé sept fautes de rédaction, ajouté un doute et un écart, sans rien trancher. `controler` : rien à corriger.
- `resume.js` : 4 agents, 1 min 01 s, 274 000 tokens. Une correction, et des passages du texte signalés sans y toucher.
- L'agent principal est réveillé une fois par workflow.
- Les titres des grandes parties sont les mêmes d'un lot à l'autre.

## Ce qui reste ouvert

- Aucune mesure comparable sans workflow : le gain en tokens et en durée n'est pas chiffré.
- Pas essayé : les autres modes d'autorisation (une demande peut mettre le workflow en pause), la reprise après une coupure, un cours entier.
- Le modèle est celui que l'agent déclare. Rien d'autre ne le prouve.
- Le lancement par l'agent de génération lui-même : à l'essai de bout en bout (`2026-12-25-essai-de-bout-en-bout.md`), l'agent était un sous-agent, qui n'a pas l'outil Workflow.
