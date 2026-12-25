# Consignes du projet

## Qui peut modifier le skill
- **Agent de génération** (utilise le skill pour transcrire, rédiger, produire un PDF), sous-agents compris :
  ne modifie **en aucun cas** `skills/transcription-cours-video/`, même sur demande de l'utilisateur.
  Il signale le problème pour qu'il soit confié à un agent de conception.
- **Agent de conception** (session ouverte pour faire évoluer le skill) : seul autorisé à le modifier.

## Agent de conception : trois règles de structure
1. **Un fichier, un sujet.** Son nom dit ce sujet. Jamais de fichier `commun`, `utils`, `outils`, `divers`, `helpers`.
   Un nom qui demande un « et » annonce deux fichiers.
2. **Chaque information a un seul domicile.** Les autres fichiers y renvoient, ils ne la recopient pas.
3. **Les dépendances vont dans un seul sens** : `socle` < paquets partagés < phases, dans l'ordre < scripts
   numérotés. La phase 3 ne lit que le pivot.

Avant de modifier, lire :
- `conception/architecture.md` : où se range chaque chose ;
- la recette du cas dans `conception/recettes/` ;
- `conception/verifier.md` : ce qu'il faut lancer avant de dire que c'est fait.

Une décision qui change le comportement du skill se note dans `conception/decisions/`, un fichier daté par sujet.
