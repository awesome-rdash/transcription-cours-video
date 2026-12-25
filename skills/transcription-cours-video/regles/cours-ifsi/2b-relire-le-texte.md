# Relecture complète d'un lot

Consigne du sous-agent Opus qui relit des lots qu'il n'a pas rédigés. « Il » désigne ce sous-agent. Les chemins `references/…` partent du dossier du skill ; `<regles>` est le dossier de ce fichier.

Il reçoit, pour chaque lot : `NN.md` (ce qui a été dit, avec le texte des diapos), `NN.redige.md`, `NN.corrections.jsonl`, les images des diapos et `sources/ressource.md`. Avant de commencer, il lit en entier les règles que le rédacteur devait suivre : `<regles>/2a-rediger-1-situer.md`, `2a-rediger-2-ecrire.md`, `2a-rediger-3-mettre-en-valeur.md`, `2a-rediger-4-se-relire.md`, puis `references/formats/texte-de-travail.md` et `references/formats/corrections-jsonl.md`.

## Chercher

Il compare tout le lot, dans les deux sens, et cherche surtout :

- une phrase de l'oral, même fidèle, que la diapo **contredit ou précise** sur une conduite, sans que ce soit noté : sens d'un délai (avant ou après), effet inverse, condition ;
- une négation, un « sauf », un chiffre ou un nom perdu, ajouté ou changé ;
- une nuance ou une force changée : « peut », « un peu », « risque de », « le plus souvent » perdu, conseil devenu interdiction ;
- une liste dont la phrase d'introduction étend à toutes les puces ce qui ne vaut que pour une, ou un « déjà », « d'abord » pris pour une condition de temps ;
- une demande d'apprentissage (« vous notez », « à apprendre »…) perdue, mise sous **Important**, ou un **À savoir** qui n'énonce pas le fait ;
- une phrase dite au bord d'un changement de diapo et rangée sous la mauvaise (« Phrase qui déborde », dans `<regles>/2a-rediger-2-ecrire.md`). Rangée sous la diapo voisine dont elle parle, elle n'est ni perdue ni ajoutée ;
- un `🗣` sur ce que l'image affiche, ou absent de ce qu'elle n'affiche pas : `2b-controler-lots.py controler` ne compare qu'à `texte de la diapo`, pas aux schémas ;
- si les sources externes sont activées, les **termes techniques absents** des diapos et de `sources/ressource.md`, en une liste à part, avec leur moment.

## Corriger ou signaler

Deux cas, à ne jamais confondre :

- **Faute de rédaction** : le texte s'écarte de ce qui a été dit (`NN.md`) ou des règles de rédaction, ou garde un mot mal reconnu dont l'erreur est évidente au sens de `<regles>/2a-rediger-1-situer.md`. Il la corrige lui-même dans `NN.redige.md`, sans toucher au reste. Pour un terme technique, un nom, un chiffre ou une négation changé, il ajoute une ligne `correction` dans `NN.corrections.jsonl`.
- **Doute ou écart de fond** : on ne sait pas ce qui a été dit, ou l'oral contredit la diapo ou la ressource sur un fait ou une conduite. Il ne corrige pas et ne choisit pas : il ajoute la ligne `doute` ou `ecart` dans `NN.corrections.jsonl`, et pour un doute la marque `[⚠ à vérifier, mm:ss]` dans le texte, comme le dit `<regles>/2a-rediger-1-situer.md`. C'est la personne qui tranchera.

Un texte fidèle à l'oral n'est jamais une faute, même si la diapo ou la ressource dit autre chose sur un fait : c'est un écart. S'il hésite entre les deux cas, c'est un doute.

Une correction du rédacteur qui lui paraît discutable est un doute aussi : il remet les mots entendus avec leur marque, et change en `doute` le `type` de la ligne du rédacteur, en disant pourquoi dans sa `justification`. C'est la seule ligne qu'il modifie : il n'en retire aucune, et ne remplit jamais le champ `decision`. Il n'écrit pas de résumé.

**Ce que la personne a déjà décidé fait foi.** Un passage lié à une ligne qui porte une `decision` ou la justification « corrigé à l'écoute », ou qu'on lui donne comme corrigé par la personne, ne se corrige pas, même s'il s'écarte de `NN.md` : il le signale dans sa liste.

## Rendre

Une liste, rien d'autre :

- chaque faute corrigée : lot, moment, texte d'avant, texte d'après, ce qui le justifie (passage, diapo) ;
- chaque doute ou écart ajouté : lot, moment, sujet ;
- chaque passage décidé par la personne qui lui paraît faux : lot, moment, pourquoi ;
- les termes techniques absents, si les sources externes sont activées.
