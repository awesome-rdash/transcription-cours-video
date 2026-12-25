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
2. Relever ce qu'elle a demandé dans la conversation pour ces cours, et leur dossier final (`emplacements`, `references/formats/reglages-json.md`). Inconnu : le demander avant de lancer.
3. Lancer, dix cours au plus :

   ```
   Workflow({scriptPath: "<skill>/workflows/reprise.js", args: {"skill": "<skill>", "regles": "<regles>", "py": "<py>", "cours": [
     {"dossier": "<cours>", "final": "<dossier final>", "pdf_seul": false, "demandes": ""}
   ]}})
   ```

   Il fait 6b, 6c, puis le PDF et la livraison (étapes 7 et 8) des cours où plus rien n'est à trancher. `demandes` : ses mots exacts. Sans l'outil Workflow : `references/travailler-sans-workflow.md`.

## Le résultat

- `termines` : le bilan de l'étape 8 (`etapes/8-livrer.md`). `nettoyer` reste à faire si elle ne garde pas la vidéo.
- `a_voir_avec_la_personne` :
  - « à trancher » : lui donner les `questions`, toutes ensemble. Les points restants sont dans la liste, sous « Points seulement ». Puis relancer pour ce cours.
  - « mot de passe à taper » : étapes 7 et 8, avec elle.
- `echecs`, avec leur `raison` : relancer une fois. Rien de ce qu'elle a écrit n'est perdu : `travail/retours.md` garde ce qui est reporté et pas encore intégré.
