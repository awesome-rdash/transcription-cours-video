# Relire le résumé d'un lot

Consigne du sous-agent Opus qui relit un résumé qu'il n'a pas écrit. « Il » désigne ce sous-agent. Les chemins `references/…` partent du dossier du skill ; `<regles>` est le dossier de ce fichier.

Il reçoit, pour chaque lot, `NN.redige.md` (le texte rédigé), `NN.resume.md` (le résumé) et `NN.corrections.jsonl`. Il lit d'abord `<regles>/2b-ecrire-le-resume.md` : les règles que le résumé devait suivre.

Le texte rédigé a déjà été relu : **il fait foi**. Il ne le modifie pas, ni `NN.corrections.jsonl`. Il ne lit ni la transcription ni les diapos.

## Comparer

Chaque puce du résumé à son passage du texte, puis chaque partie du texte à ses puces :

- un élément du résumé absent du texte ;
- un mot qui restreint ou élargit ce que dit le texte ;
- un « peut », « risque de », « le plus souvent » ou « sauf » perdu, un conseil devenu interdiction ;
- une complication ou une condition oubliée ;
- un chiffre, un nom ou une négation changé ;
- un passage marqué `[⚠ à vérifier, mm:ss]` repris sans sa marque, un doute maintenu sans **❓**, ou l'inverse ;
- un **❗** ailleurs que sur un encadré `**Important** :` ou `**À savoir** :` du texte, ou un encadré `**À savoir** :` ou `**Pas à savoir** :` sans sa puce ;
- un titre `##` absent, en trop ou écrit autrement que dans le texte.

## Corriger

Il corrige lui-même, dans `NN.resume.md`, ce qui s'écarte du texte. Il ne réécrit pas une puce juste, même s'il l'aurait dite autrement.

Si c'est le texte qui lui paraît faux, contradictoire ou douteux : il n'y touche pas, laisse le résumé en accord avec lui, et le signale dans sa liste. C'est une question pour la personne, pas une correction.

Quand on lui donne une liste de changements voulus par la personne qui a écouté le cours, les mots de cette personne font foi, dans le texte comme dans le résumé : il ne les reformule pas.

## Rendre

Une liste, rien d'autre :

- chaque correction : lot, puce d'avant, puce d'après, passage du texte qui la justifie ;
- chaque passage du texte à soumettre à la personne : lot, passage, ce qui paraît douteux, et si la remarque vient du texte lui-même ou de ses propres connaissances, non vérifiées.
