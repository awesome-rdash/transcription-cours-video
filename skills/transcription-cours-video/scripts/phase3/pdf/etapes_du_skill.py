"""Les étapes et qui y fait quoi : repris par la notice du PDF et par docs/."""

# Notice : (étape, {qui: ce qu'il fait}, scripts). Repris par docs/generer.py.
# La notice numérote les étapes par leur rang, pour le lecteur ; la phase se lit dans le nom des scripts.
ETAPES = [
    (
        "Récupérer",
        {"ordinateur": "copie l'audio, la vidéo et les documents du cours."},
        "1-recuperer-video.py, 1-lire-documents.py",
    ),
    (
        "Extraire les diapos",
        {
            "ordinateur": "extrait une image par diapo, ou prend la page du support s'il est fourni.",
            "IA": "donne les titres, et choisit l'image quand la vidéo et le support diffèrent.",
        },
        "1-extraire-diapos.py, 1-analyser-support.py",
    ),
    (
        "Transcrire",
        {
            "ordinateur": "écrit tout ce qui est dit, par reconnaissance vocale, sans rien envoyer en ligne.",
            "IA": "compare le contenu de chaque vidéo à son titre.",
            "humain": "décide de la répartition, si un cours est mal titré ou à cheval sur deux vidéos.",
        },
        "2a-transcrire-audio.py, 2a-repartir-cours.py",
    ),
    (
        "Rédiger",
        {
            "ordinateur": "coupe la transcription en lots.",
            "IA": "corrige les mots mal reconnus et rédige, avec la consigne de ne rien ajouter.",
        },
        "2a-decouper-lots.py",
    ),
    (
        "Relire, préparer les doutes, résumer",
        {
            "ordinateur": "cherche les diapos oubliées et les nombres absents de la source, puis réécoute les "
            "passages douteux.",
            "IA": "un modèle qui n'a pas rédigé relit tout le texte contre l'oral et les diapos et en corrige les "
            "fautes, avec des sources externes si demandé. Le résumé est écrit ensuite, puis relu.",
        },
        "2b-controler-lots.py, 2b-reecouter-passages.py, 2b-dater-paragraphes.py, 2b-assembler-pivot.py",
    ),
    (
        "Trancher, intégrer, contrôler",
        {
            "humain": "décide pour chaque doute et chaque écart entre l'oral, la diapo ou une source externe. "
            "Sans cela, le PDF reste provisoire. Peut aussi écouter tout le cours et corriger le texte : c'est "
            "facultatif.",
            "IA": "reporte ses décisions et ses corrections partout où elles s'appliquent, sans rien changer d'autre, "
            "puis contrôle chaque point modifié.",
        },
        "2c-ecouter-cours.py, 2c-trancher-doutes.py",
    ),
    (
        "Mettre en page",
        {
            "ordinateur": "réunit les textes, les images et la liste des corrections dans ce PDF, et agrandit les "
            "diapos au texte trop petit."
        },
        "3-exporter-pdf.py",
    ),
]
