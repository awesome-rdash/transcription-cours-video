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
        {"ordinateur": "écrit tout ce qui est dit, par reconnaissance vocale, sans rien envoyer en ligne."},
        "3-transcrire-audio.py",
    ),
    (
        "Rédiger",
        {
            "ordinateur": "coupe la transcription en lots.",
            "IA": "corrige les mots mal reconnus, rédige et résume, avec la consigne de ne rien ajouter.",
        },
        "4-decouper-en-lots.py",
    ),
    (
        "Relire et préparer les doutes",
        {
            "ordinateur": "cherche les diapos oubliées et les nombres absents de la source, puis réécoute les "
            "passages douteux.",
            "IA": "relit tout le texte et le compare à l'oral et aux diapos, avec des sources externes si demandé.",
        },
        "5-controler-et-assembler.py, 3-transcrire-audio.py",
    ),
    (
        "Trancher et intégrer",
        {
            "humain": "décide pour chaque doute et chaque écart entre l'oral et la diapo. Sans cela, pas de PDF. "
            "Peut aussi écouter tout le cours et corriger le texte : c'est facultatif.",
            "IA": "reporte ses décisions et ses corrections partout, puis relit les parties modifiées.",
        },
        "6-ecouter-et-corriger.py, 6-trancher-doutes.py",
    ),
    (
        "Mettre en page",
        {"ordinateur": "réunit les textes, les images et la liste des corrections dans ce PDF."},
        "7-creer-pdf.py",
    ),
]
