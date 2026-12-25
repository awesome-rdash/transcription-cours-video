# 1. Récupérer les sources

Un dossier par cours. Les informations connues vont sur l'entrée standard :

```
<py> <skill>/scripts/0-suivre-cours.py creer <dossier de travail> <<'FIN'
{les informations connues, au format de `references/formats/fiche-du-cours.md`}
FIN
```

Lire `references/formats/fiche-du-cours.md` avant de lancer cette commande : il donne les champs et leurs valeurs. Ce que contiendra le dossier : `references/formats/dossier-du-cours.md`.

Si l'utilisateur a choisi de partir de sous-titres existants : `1-recuperer-video.py sous-titres <cours> <fichier|url>`. Plus tard, `2a-transcrire-audio.py lancer` les prend sans rien transcrire (`etapes/2a-transcrire-l-audio.md`).

```
<py> <skill>/scripts/1-recuperer-video.py audio <cours> <source>
<py> <skill>/scripts/1-recuperer-video.py video <cours> <source>      # inutile pour un fichier local
<py> <skill>/scripts/1-lire-documents.py <cours> <support et autres documents>  # les garde, et met leur texte page par page dans sources/ressource.md
```

Ne jamais écrire l'adresse directe d'un flux dans un fichier ni dans un argument de commande : la passer sur l'entrée standard avec `-` comme source. Seul le lien de la page est gardé.

Panopto se récupère en une fois avec `1-recuperer-video.py page`, voir `references/plateformes/panopto.md`.
