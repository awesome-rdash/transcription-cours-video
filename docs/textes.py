"""Les textes de la documentation : ce que generer.py met en page, hors notice du PDF et aide des scripts."""

# generer.py ouvre le chemin des scripts du skill avant d'importer ce fichier.
from phase3.dossier.nommer_fichiers_export import TYPES
from phase3.pdf.sections_du_pdf import SECTIONS

# Étapes du dossier etapes/ que la notice ne cite pas : elles ne concernent pas le lecteur du PDF.
PREPARER = (
    "Préparer",
    {
        "ordinateur": "liste les vidéos : ✅ faite, 🟠 commencée, 🔴 pas encore faite.",
        "IA": "regarde la source et pose toutes ses questions en un seul message.",
        "humain": "répond une fois : vidéos, droits, support, dossiers, PDF, modèle, niveau de relecture.",
    },
    "0-installer-environnement.py, 0-suivre-cours.py, 0-migrer-cours.py",
)


LIVRER = (
    "Exporter",
    {
        "ordinateur": "range tout sous des noms lisibles, dans un dossier à part, et en livre une copie si demandé.",
        "IA": "fait le bilan : corrections, décisions, doutes maintenus, ce qui manque.",
    },
    "3-exporter-dossier.py",
)


# Par étape, dans l'ordre : (ton intervention, ce qui est produit, ce qui protège le contenu).
DETAILS = [
    (
        "Tu réponds aux questions. Rien n'est téléchargé avant.",
        ["fiche.json"],
        "Les droits et le choix des vidéos n'ont pas de réponse par défaut : Claude ne les suppose jamais.",
    ),
    (
        "Tu te connectes toi-même à la plateforme si elle demande un compte.",
        ["sources/ : audio, vidéo, documents reçus et leur texte"],
        "L'adresse d'un flux n'est écrite dans aucun fichier. Seul le lien de la page est gardé.",
    ),
    (
        "",
        ["images/", "sources/diapos.json"],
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
        ["travail/lots/, relus", "pivot.json"],
        "La relecture est faite par Opus, dans un agent qui n'a pas rédigé. Le résumé est écrit après elle, "
        "puis relu par un autre agent. L'agent qui note l'heure des paragraphes ne touche pas au texte. "
        "Aucun doute n'est tranché ici.",
    ),
    (
        "Dans une page, tu écoutes chaque passage douteux et tu cliques ta réponse, ou « impossible à savoir ». "
        "Obligatoire seulement pour une version définitive. Tu peux aussi y écouter tout le cours et corriger le "
        "texte, et continuer un autre jour sans Claude, depuis un raccourci qui liste tes cours.",
        ["travail/ecoute.json", "pivot.json, avec tes décisions"],
        "Claude peut conseiller une réponse, mais ne décide jamais à ta place. "
        "Tes mots sont repris tels quels, la même erreur est corrigée là où elle revient, et rien d'autre ne change. "
        "Tant qu'il reste un point ou une correction à reporter, le PDF est « provisoire », et le dit. "
        "Sans écoute du cours, les fichiers disent « Pas de relecture humaine ».",
    ),
    (
        "Tu tapes le mot de passe dans une fenêtre, si tu veux un PDF protégé.",
        [f"… - {TYPES['pdf'][0]}.pdf"],
        "Facultative. Le mot de passe ne passe jamais par la conversation.",
    ),
    (
        "",
        ["<cours exportés>/IFSI/S3/UE 2.11/CM 4/, par exemple"],
        "Une copie livrée ailleurs n'écrase jamais un fichier d'un autre cours. "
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
    ("Sources externes", "Au niveau 3 : collèges d'enseignants, HAS, tes propres références.", True),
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
        "Niveau de relecture",
        "1, rapide : l'IA relit tout, et rien n'est attendu de toi. Les points non tranchés restent montrés, et les "
        "fichiers disent « Pas de relecture humaine ».",
        "2 : tu écoutes aussi tout le cours et tu corriges le texte. Prévois au moins sa durée. 3, par défaut : en "
        "plus, les doutes et les termes techniques absents des diapos sont cherchés dans des sources externes, "
        "listées en page 2 du PDF.",
    ),
    (
        "Support projeté",
        "Aucun : les images sont des captures de la vidéo.",
        "Le fichier des diapos : images nettes, et termes techniques mieux reconnus.",
    ),
    ("PDF", "Non : le texte, le résumé, les corrections et les images.", "Oui, avec ou sans mot de passe."),
    (
        "Emplacements",
        "Un dossier de travail, et un dossier d'export qui a tout ce qui se lit.",
        "En plus, une copie sans audio ni vidéo ailleurs, par exemple dans un dossier synchronisé.",
    ),
]


PARTIES_PDF = [
    ("Page de garde", "titre, UE, intervenant, période, plan du cours"),
    ("Fiche technique", "source, droits, modèles, sources consultées et citées"),
    ("Notice", "comment le document a été fait"),
    ("Sommaire", "liens vers chaque partie"),
    (SECTIONS["resume"], "les points clés, en puces"),
    (SECTIONS["texte-redige"], "les repères, puis tout le contenu, avec les diapos"),
    (SECTIONS["corrections"], "chaque point, avec sa minute"),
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
        "Quelques termes, seulement au niveau de relecture 3. Jamais le nom de l'intervenant ni un extrait.",
    ),
]


def exporte(cle, role):
    return f"… - {TYPES[cle][0]}", role, True


# (nom, rôle, vrai s'il est dans le dossier d'export)
ARBRE = [
    exporte("pdf", "seulement si demandé : résumé, texte avec les images, corrections, décisions"),
    exporte("audio", "l'enregistrement, et la vidéo si tu la gardes, sans place en plus sur le disque"),
    exporte("donnees", "tout le cours en un fichier, pour un site ou un autre programme"),
    exporte("cartes", "le texte rangé par page du support, pour un générateur de cartes"),
    ("images/", "une image par diapo", True),
    ("transcription-brute.md", "sortie de la reconnaissance vocale, erreurs comprises", False),
    ("pivot.json", "ce que lisent les exports", False),
    ("exports.json", "ce que tu veux en sortie, et où c'est", False),
    ("fiche.json", "titre, intervenants, droits, niveau de relecture", False),
    ("sources/", "ce qui a été récupéré : audio (toujours gardé), vidéo, support, documents", False),
    ("travail/", "données de reprise et textes en cours", False),
]
