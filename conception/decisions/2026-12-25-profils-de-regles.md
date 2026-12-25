# Les règles d'écriture à part du moteur (25 décembre 2026)

Version 0.12.0.

## Pourquoi

Ce qu'est un bon texte (consignes, encadrés, seuils) était mêlé à ce qui fait tourner le skill : dans les étapes, dans `references/` et dans des constantes Python. Changer une règle de rédaction pouvait casser un script, et rien ne permettait d'autres règles pour une conférence.

## Ce qui a été décidé

- **Un profil est un dossier**, `regles/<profil>/` : une consigne par rôle, et `profil.json` pour ce que les scripts doivent savoir (encadrés, légendes, seuils).
- **Un seul est livré, `cours-ifsi`**, avec les règles d'avant, sans en changer une.
- **Le moteur ne connaît que des rôles.** Les étapes et les workflows écrivent `<regles>/2b-relire-le-texte.md`. Aucun script ne contient un mot d'encadré d'un profil ni le nom d'une consigne : un test le vérifie.
- **Le champ `profil` de la fiche le choisit**, `cours-ifsi` s'il est absent. La question n'est pas posée tant qu'il n'y en a qu'un.
- **Restent au moteur, pour tous les profils** : le format du texte de travail, l'encadré Écart et la marque 🗣, les rôles et leurs modèles, les règles jamais négociables de `SKILL.md`. Un doute se signale de la même façon partout.
- **Une consigne d'agent nomme ses fichiers un par un.** À l'essai, un rédacteur à qui l'on disait « les quatre `2a-rediger-*.md` » en a sauté un.

## Ce qui a été écarté

- Un profil qui hérite d'un autre : un sous-agent devrait lire deux dossiers et savoir lequel l'emporte.
- Sortir la légende 🗣 et les réponses proposées de la page d'écoute : elles parlent du format commun.

## Ce qui reste ouvert

- Aucun second profil n'a été essayé.
