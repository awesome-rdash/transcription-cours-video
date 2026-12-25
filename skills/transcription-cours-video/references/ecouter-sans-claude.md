# Écouter quand on veut, sans Claude

La personne peut relire un ou plusieurs cours après avoir fermé Claude, dans l'ordre de son choix. Une page liste tous les cours prêts, avec leur avancement ; un clic ouvre celui qu'elle choisit, là où elle s'était arrêtée.

## Le raccourci

Une fois par machine, avec son accord :

```
<py> <skill>/scripts/6-ecouter-et-corriger.py raccourci
```

Il pose « Écoute des cours » sur le Bureau (Windows ; ailleurs, le script donne la commande à lancer). Lui dire :

- double-cliquer dessus ouvre la page ; la fenêtre réduite dans la barre des tâches la fait tourner, la fermer l'arrête ;
- tout est enregistré au fur et à mesure ;
- un cours fini, cliquer sur « J'ai fini », puis dire à Claude, quand elle veut : « reprends les cours écoutés ».

Pour ouvrir la même page depuis Claude : `6-ecouter-et-corriger.py accueil`, en tâche de fond, comme `ouvrir` (`etapes/6-trancher.md`). Ne pas ouvrir le même cours avec `ouvrir` pendant ce temps.

## « Reprends les cours écoutés »

1. `<py> <skill>/scripts/6-ecouter-et-corriger.py avancement` : les cours finis à reprendre, et ceux en cours d'écoute. Reprendre les premiers seulement, ou ceux que la personne nomme. Ne pas toucher aux autres.
2. Relever ce qu'elle a demandé dans la conversation pour ces cours.
3. Lancer, dix cours au plus :

   ```
   Workflow({scriptPath: "<skill>/workflows/reprise.js", args: {"skill": "<skill>", "regles": "<regles>", "py": "<py>", "cours": [
     {"dossier": "<cours>", "demandes": ""}
   ]}})
   ```

   Il fait 6b et 6c, jusqu'à l'assemblage. `demandes` : ses mots exacts. Sans l'outil Workflow : `references/travailler-sans-workflow.md`.

## Le résultat

- `prets` : enchaîner tout de suite avec `workflows/3-exporter-cours.js`, selon `etapes/8-livrer.md`, avec `definitif: true` et les mêmes `demandes`.
- `a_voir_avec_la_personne` : lui donner les `questions`, toutes ensemble. Les points restants sont dans la liste, sous « Points seulement ». Puis relancer pour ce cours. Elle préfère le lire avant de répondre : l'exporter avec `definitif: false`, seulement si elle le demande.
- `echecs`, avec leur `raison` : relancer une fois. Rien de ce qu'elle a écrit n'est perdu : `travail/retours.md` garde ce qui est reporté et pas encore intégré.
