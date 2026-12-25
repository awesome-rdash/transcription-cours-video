# L'ordre des sources externes (25 décembre 2026)

Version 0.8.0.

## Pourquoi

Sur un cours de médecine, près de la moitié des points sourcés citaient PubMed Central, alors que la personne avait mis un dossier de collèges dans ses réglages et que le chapitre utile y était. Des agents avaient écarté ces fichiers d'eux-mêmes, sans le lui demander, à cause d'un filigrane. D'autres points citaient des cours d'universités qu'elle n'avait pas choisis.

## Ce qui a été décidé

- **Les collèges de la personne d'abord**, puis la HAS et les sociétés savantes, PubMed Central en dernier. On ne descend que si ce qui précède ne répond pas.
- **Un agent n'écarte jamais une source des réglages.** La personne l'a choisie, la provenance du fichier la regarde. L'ancienne phrase sur les copies de référentiels payants, lue comme une interdiction, est remplacée.
- **La liste est fermée.** Une autre source se propose et ne se cite qu'une fois approuvée. Le champ `sources` des réglages sert de liste approuvée : pas de nouveau champ.
- **Personne absente** : le point reste sans source et la proposition va dans le bilan. Une source en moins vaut mieux qu'une source non choisie.

## Ce qui reste ouvert

- Aucun script ne refuse une source hors liste : la règle tient par la consigne seule.
- Les cours déjà faits gardent leurs sources.
- Pas encore essayé avec un vrai agent.
