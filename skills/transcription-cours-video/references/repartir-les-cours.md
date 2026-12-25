# Répartir les vidéos en cours réels

Le titre affiché sur la plateforme peut être celui d'un autre cours, et un cours peut commencer dans une vidéo et finir dans une autre. À faire après la transcription et avant toute rédaction : ensuite, il faudrait tout rédiger de nouveau. `4-decouper-en-lots.py` refuse une vidéo dont le contenu n'a pas été vérifié.

## 1. Regarder

**Une vidéo seule** : `<py> <skill>/scripts/3-repartir-cours.py apercu <cours>`. Comparer au titre, avec `references/reperer-les-cours.md`. Elle est conforme : passer au point 3, sans question.

**Plusieurs vidéos** : un groupe par UE ou par enseignement, avec **toutes** ses vidéos transcrites, même celles que la personne n'a pas demandées : le morceau manquant est souvent dans la voisine. Une vidéo pas encore transcrite n'y entre pas.

```
Workflow({scriptPath: "<skill>/workflows/repartition.js", args: {
  "skill": "<skill>", "py": "<py>",
  "groupes": [{"nom": "UE 2.1", "cours": ["<cours>", "<autre cours>"]}]
}})
```

- Chemins complets, avec des `/`. `args` est un objet JSON, pas un texte. Il tourne en tâche de fond, sans rien modifier.
- `echecs` et `oubliees` : relancer une fois avec ces seuls groupes.
- Sans l'outil Workflow : un sous-agent (`model: "opus"`) par groupe, avec `references/reperer-les-cours.md` pour consigne et la liste des dossiers.

## 2. Montrer et demander

Tout est conforme : le dire en une phrase, sans question. Sinon, un seul message pour tous les groupes :

1. ce que contient chaque vidéo **non conforme**, et le nombre des autres ;

   | Vidéo (titre affiché) | De – à | Contenu réel | Indice |
   |---|---|---|---|

2. les cours proposés, numérotés : « **1. Vaccinations** = « Infections chez les enfants » 1:14:28 – fin + « Vaccinations », en entier » ;
3. ce qui est incertain ou introuvable, et une seule question : « ok », ou une correction, « 1 : coupe à 1:12 ».

À lui demander dans le même message, s'il y a lieu :

- **Un morceau d'un cours qu'elle n'a pas demandé** : le faire aussi, ou le laisser de côté ?
- **Un début ou une fin introuvable** : récupérer la vidéo voisine, si elle existe, ou faire le cours incomplet ? Incomplet : le noter dans `manques` (`references/formats/infos-json.md`).
- **Numéro, intervenant et support du vrai cours**, si on ne les connaît pas : ceux de la plateforme suivent le titre affiché, donc peut-être un autre cours.

**Attendre sa réponse. Ne jamais répartir sans elle**, même quand c'est évident : c'est elle qui sait quel cours a été donné.

## 3. Appliquer

Vidéos conformes, toutes à la fois :

```
<py> <skill>/scripts/3-repartir-cours.py confirmer <cours> <autre cours>
```

Une vidéo que la personne veut garder telle quelle malgré un écart se confirme aussi.

Puis chaque cours réel, y compris une inversion simple (un seul extrait, toute la vidéo) :

```
<py> <skill>/scripts/3-repartir-cours.py composer <dossier de travail> <<'FIN'
{"titre": "Vaccinations", "numero": "9", "intervenants": [], "extraits": [
  {"cours": "<dossier de la première vidéo>", "debut": "1:14:28", "fin": null},
  {"cours": "<dossier de la suivante>", "debut": 0, "fin": null}]}
FIN
```

- `extraits` dans l'ordre du cours. `fin` à `null` : jusqu'au bout. Les autres champs sont ceux de `references/formats/infos-json.md` ; droits, UE et choix de l'étape 0 sont repris de la première vidéo, sauf si on les donne.
- Il crée `<dossier de travail>/cours-recomposes/<cours>/`, avec le texte, les diapos et l'audio d'un seul tenant. Les vidéos d'origine ne changent pas. Compter plus d'une minute par heure de cours : le lancer en tâche de fond, un cours après l'autre.
- **Lire les phrases affichées** de part et d'autre de chaque coupure : celle « laissée » doit appartenir à l'autre cours, celle « gardée » à celui-ci. Sinon, relancer avec une autre minute : le même dossier est refait, tant que la rédaction n'a pas commencé.
- Regarder la première planche, `travail/planche-01.png` : une diapo de l'autre cours a pu rester en tête. La retirer avec `null` (`2-extraire-diapos.py titrer`, `etapes/2-extraire-diapos.md`).
- Support projeté et documents du **vrai** cours : `2-analyser-support.py remplacer` et `1-lire-documents.py`, sur le nouveau dossier (`etapes/2-extraire-diapos.md`).

La suite (étapes 4 à 8) se fait sur les cours recomposés et sur les vidéos conformes, jamais sur une vidéo répartie.
