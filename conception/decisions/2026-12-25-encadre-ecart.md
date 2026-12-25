# L'encadré Écart (25 décembre 2026)

Version 0.7.0. La 0.6.0 est prise par la branche `cours-et-videos`, pas encore fusionnée.

## Pourquoi

Une fois un point tranché, le texte ne gardait que ce qui était retenu. Quand une source externe disait autre chose, l'oral, la source et la décision n'étaient réunis que dans le tableau « Corrections et décisions », en fin de PDF. Le lecteur du passage ne savait pas qu'une recommandation le contredit.

## Ce qui a été décidé

- **Un encadré `**Écart** :` après le passage** : ce qui a été dit, ce que dit la source, ce qui est retenu et par qui. Il n'arbitre pas.
- **Seulement si la source change un fait ou une conduite.** Une source qui confirme reste dans le tableau : trop d'encadrés cacheraient les vrais écarts.
- **Une ligne pour l'oral, une pour la source, une pour le choix** : demandé par la personne, plus vite lu qu'un paragraphe.
- **Pas dans le résumé** : choix de la personne.
- **Un écart entre l'oral et la diapo, sans autre source, n'a pas d'encadré** : la diapo est à côté du texte, et le tableau le garde.
- **Un champ `ecart_source`, vrai ou faux**, rempli à l'étape 6b, après la décision : avant elle, on ne sait pas s'il reste un écart. Le contrôle compte les encadrés d'après lui, comme pour **Doute**, et bloque le PDF s'ils ne correspondent pas.
- **Champ absent : signalé, sans bloquer.** Les cours déjà tranchés ne l'ont pas, et leur PDF doit pouvoir se refaire.
- **Les nombres de la source ne sont admis que dans l'encadré** : ailleurs dans le texte, `controler` les signale toujours.

## Ce qui reste ouvert

- Pas essayé avec un vrai agent qui intègre les retours d'un cours dont les sources externes sont activées. C'est lui qui juge si la source change un fait.
