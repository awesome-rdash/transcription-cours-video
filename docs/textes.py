"""Les textes de la documentation : ce que generer.py met en page, hors notice du PDF et aide des scripts."""

# generer.py ouvre le chemin des scripts du skill avant d'importer ce fichier.
from pdf.sections import SECTIONS

# Étapes du dossier etapes/ que la notice ne cite pas : elles ne concernent pas le lecteur du PDF.
PREPARER = (
    "Préparer",
    {
        "ordinateur": "liste les vidéos : ✅ faite, 🟠 commencée, 🔴 pas encore faite.",
        "IA": "regarde la source et pose toutes ses questions en un seul message.",
        "humain": "répond une fois : vidéos, droits, support, dossiers, PDF, modèle, sources externes, écoute.",
    },
    "0-installer-environnement.py, 0-suivre-cours.py",
)


LIVRER = (
    "Livrer",
    {
        "ordinateur": "copie les fichiers finaux sous un nom lisible, et supprime la vidéo si demandé.",
        "IA": "fait le bilan : corrections, décisions, doutes maintenus, ce qui manque.",
    },
    "8-livrer-fichiers.py",
)


# Par étape, de 0 à 8 : (ton intervention, ce qui est produit, ce qui protège le contenu).
DETAILS = [
    (
        "Tu réponds aux questions. Rien n'est téléchargé avant.",
        ["travail/infos.json"],
        "Les droits et le choix des vidéos n'ont pas de réponse par défaut : Claude ne les suppose jamais.",
    ),
    (
        "Tu te connectes toi-même à la plateforme si elle demande un compte.",
        ["travail/audio.*", "travail/ressource.md"],
        "L'adresse d'un flux n'est écrite dans aucun fichier. Seul le lien de la page est gardé.",
    ),
    (
        "",
        ["images/", "travail/diapos.json"],
        "Une page du support qui diffère de la vidéo n'est pas prise d'office : l'intervenant a pu annoter sa diapo.",
    ),
    (
        "Tu donnes le feu vert après un extrait de 90 secondes et une durée estimée. Ensuite, si une vidéo ne contient "
        "pas le cours de son titre, tu valides ou tu corriges la répartition proposée.",
        ["travail/segments.jsonl", "cours-recomposes/, si un cours est à cheval sur plusieurs vidéos"],
        "Chaque passage est écrit dès qu'il est prêt : après une coupure, la transcription repart de là. "
        "Une vidéo au contenu pas vérifié ne peut pas être rédigée.",
    ),
    (
        "",
        ["transcription-brute.md", "travail/lots/"],
        "Seules les erreurs évidentes sont corrigées. Le reste est marqué, jamais deviné.",
    ),
    (
        "",
        ["texte-redige.md", "resume.md", "corrections.md", "fiche-technique.json", "pivot.json"],
        "La relecture est faite par Opus, dans un agent qui n'a pas rédigé. Le résumé est écrit après elle, "
        "puis relu par un autre agent. Aucun doute n'est tranché ici.",
    ),
    (
        "Dans une page, tu écoutes chaque passage douteux et tu cliques ta réponse, ou « impossible à savoir ». "
        "Obligatoire seulement pour un PDF. Tu peux aussi y écouter tout le cours et corriger le texte, "
        "et continuer un autre jour sans Claude, depuis un raccourci qui liste tes cours.",
        ["corrections.md, avec tes décisions", "travail/ecoute.json"],
        "Claude peut conseiller une réponse, mais ne décide jamais à ta place. "
        "Tes mots sont repris tels quels, la même erreur est corrigée là où elle revient, et rien d'autre ne change. "
        "Pas de PDF tant que tes corrections ne sont pas reportées. "
        "Sans écoute du cours, les fichiers disent « Pas de relecture humaine ».",
    ),
    (
        "Tu tapes le mot de passe dans une fenêtre, si tu veux un PDF protégé.",
        ["document.pdf"],
        "Facultative. Le mot de passe ne passe jamais par la conversation.",
    ),
    (
        "",
        ["<dossier final>/<cours>/"],
        "Tant que le dossier de travail reste en place, la vidéo est reconnue comme déjà faite.",
    ),
]


# (titre, sous-titre, étapes)
GROUPES = [
    ("Avant", "tu réponds une fois", [0]),
    ("Le travail", "tourne presque seul", [1, 2, 3, 4, 5]),
    ("Ta relecture", "c'est toi qui décides", [6]),
    ("À la fin", "tu reçois les fichiers", [7, 8]),
]


# Exemple inventé, dans la forme demandée par regles/cours-ifsi/.
REDIGE = [
    "Le <strong>syndrome de Lyell</strong> est une réaction cutanée <strong>rare et grave</strong>, "
    "le plus souvent due à un médicament.",
    "🗣 <strong>Attention</strong> : on arrête <strong>tout de suite</strong> le médicament suspect, "
    "sans attendre l'avis du dermatologue.",
    "🗣 <strong>À savoir</strong> : une fièvre avec des bulles sous traitement est une urgence.",
]


RESUME = "❗ Arrêter <strong>tout de suite</strong> le médicament suspect."


# (ce qui se passe, exemple, ce que fait Claude, qui tranche)
CAS = [
    (
        "Erreur évidente",
        "« syndrome de l'aïeul », et la diapo dit « syndrome de Lyell »",
        "Corrige, et note la correction avec sa minute.",
        "",
    ),
    (
        "Simple différence de mots",
        "« à haut risque » à l'oral, « à risque » sur la diapo",
        "Prend les mots de la diapo, et le note.",
        "",
    ),
    (
        "Doute",
        "on ne sait pas si l'intervenant a dit « agoniste » ou « antagoniste »",
        "Garde les mots entendus, et marque <b>[⚠ à vérifier, 1:24:16]</b>.",
        "toi",
    ),
    (
        "Écart",
        "l'oral dit « acide folinique », le polycopié « acide folique »",
        "Garde les mots de l'intervenant, et signale l'écart.",
        "toi",
    ),
]


# (titre, texte, facultatif)
LECTURES = [
    ("Première lecture", "Toute la vidéo, avec le modèle choisi.", False),
    ("Sources externes", "Si tu les as activées : collèges d'enseignants, HAS, tes propres références.", True),
    ("Deuxième lecture", "30 secondes autour du point : un autre découpage change souvent le résultat.", False),
    ("Ta décision", "Dans une page, tu réécoutes le passage et tu cliques ta réponse.", False),
]


CHOIX = [
    (
        "Modèle de transcription",
        "<code>large-v3-turbo</code> : plus rapide, avec un risque d'erreurs.",
        "<code>large-v3</code> : meilleur sur certains termes, mais saute parfois des passages ou en invente ; "
        "bien plus lent, demande une carte graphique.",
    ),
    (
        "Sources externes",
        "Non : les doutes te sont présentés avec l'oral, la diapo et tes documents.",
        "Oui : les doutes et les termes techniques absents des diapos sont aussi cherchés dans des sources fiables, "
        "listées en page 2 du PDF.",
    ),
    (
        "Écoute humaine",
        "Non : tu réponds aux doutes seulement, et les fichiers disent « Pas de relecture humaine ».",
        "Oui : dans la même page, tu écoutes tout et tu corriges le texte. Prévois au moins la durée du cours.",
    ),
    (
        "Support projeté",
        "Aucun : les images sont des captures de la vidéo.",
        "Le fichier des diapos : images nettes, et termes techniques mieux reconnus.",
    ),
    ("PDF", "Non : les fichiers <code>.md</code> et les images.", "Oui, avec ou sans mot de passe."),
    (
        "Emplacements",
        "Un seul dossier pour tout.",
        "Fichiers de travail en local, fichiers finaux ailleurs, par exemple dans un dossier synchronisé.",
    ),
]


PARTIES_PDF = [
    ("Page de garde", "titre, intervenant, UE, date"),
    ("Fiche technique", "source, droits, modèles, sources consultées"),
    ("Sommaire", "liens vers chaque partie"),
    (SECTIONS["resume"], "les points clés, en puces"),
    (SECTIONS["texte-redige"], "tout le contenu, avec les diapos"),
    (SECTIONS["corrections"], "chaque point, avec sa minute"),
    ("Notice", "comment le document a été fait"),
]


CIRCULATION = [
    (
        "Reste sur ta machine",
        "local",
        "L'audio, la vidéo, la reconnaissance vocale, la page d'écoute, le mot de passe du PDF.",
    ),
    ("Envoyé à Anthropic", "claude", "Le texte transcrit, les images des diapos et tes documents, que Claude lit."),
    (
        "Envoyé à un moteur de recherche",
        "web",
        "Quelques termes, seulement si tu actives les sources externes. Jamais le nom de l'intervenant ni un extrait.",
    ),
]


ARBRE = [
    ("document.pdf", "seulement si demandé", True),
    ("texte-redige.md", "texte rédigé, avec les images", True),
    ("resume.md", "liste à puces par partie", True),
    ("corrections.md", "corrections, doutes, écarts, décisions", False),
    ("fiche-technique.json", "versions, dates, modèles, relectures, pour un autre programme", False),
    ("pivot.json", "tout le cours en un fichier, pour un site ou un autre programme", False),
    ("transcription-brute.md", "sortie de la reconnaissance vocale, jamais modifiée", False),
    ("images/", "une image par diapo", True),
    ("travail/", "données de reprise, audio (toujours gardé) et vidéo", False),
]
