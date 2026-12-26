"""Les étapes et qui y fait quoi : repris par la notice du PDF et par docs/."""

# Notice : (étape, {qui: ce qu'il fait}, scripts). Le rang est le numéro de l'étape. Repris par docs/generer.py.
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
        "2-extraire-diapos.py, 2-analyser-support.py",
    ),
    (
        "Transcrire",
        {
            "ordinateur": "écrit tout ce qui est dit, par reconnaissance vocale, sans rien envoyer en ligne.",
            "IA": "compare le contenu de chaque vidéo à son titre.",
            "humain": "décide de la répartition, si un cours est mal titré ou à cheval sur deux vidéos.",
        },
        "3-transcrire-audio.py, 3-repartir-cours.py",
    ),
    (
        "Rédiger",
        {
            "ordinateur": "coupe la transcription en lots.",
            "IA": "corrige les mots mal reconnus et rédige, avec la consigne de ne rien ajouter.",
        },
        "4-decouper-en-lots.py",
    ),
    (
        "Relire, préparer les doutes, résumer",
        {
            "ordinateur": "cherche les diapos oubliées et les nombres absents de la source, puis réécoute les "
            "passages douteux.",
            "IA": "un modèle qui n'a pas rédigé relit tout le texte contre l'oral et les diapos et en corrige les "
            "fautes, avec des sources externes si demandé. Le résumé est écrit ensuite, puis relu.",
        },
        "5-controler-et-assembler.py, 3-transcrire-audio.py",
    ),
    (
        "Trancher, intégrer, contrôler",
        {
            "humain": "décide pour chaque doute et chaque écart entre l'oral, la diapo ou une source externe. "
            "Sans cela, pas de PDF. Peut aussi écouter tout le cours et corriger le texte : c'est facultatif.",
            "IA": "reporte ses décisions et ses corrections partout où elles s'appliquent, sans rien changer d'autre, "
            "puis contrôle chaque point modifié.",
        },
        "6-ecouter-et-corriger.py, 6-trancher-doutes.py",
    ),
    (
        "Mettre en page",
        {
            "ordinateur": "réunit les textes, les images et la liste des corrections dans ce PDF, et agrandit les "
            "diapos au texte trop petit."
        },
        "7-creer-pdf.py",
    ),
]
