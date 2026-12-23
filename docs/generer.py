"""Documentation visuelle du skill : écrit docs/index.html.

<python de l'environnement du skill> docs/generer.py

Les étapes, les repères et les avertissements viennent de la notice du PDF (mise_en_page.py), l'usage des scripts
de leur docstring. Le reste s'écrit ici. Un test vérifie que index.html est à jour.
"""

import ast
import re
import sys
from pathlib import Path

PAGE = Path(__file__).with_name("index.html")
SKILL = PAGE.parents[1] / "skills" / "transcription-cours-video"
sys.path.insert(0, str(SKILL / "scripts"))

from commun import lire_json  # noqa: E402
from mise_en_page import (  # noqa: E402
    A_SAVOIR,
    ETAPES,
    REPERE_ORAL,
    REPERES,
    SECTIONS,
    escape,
    mettre_en_valeur,
    qui_fait_quoi,
    reperes,
)

# Étapes de SKILL.md que la notice ne cite pas : elles ne concernent pas le lecteur du PDF.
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
        "Tu donnes le feu vert après un extrait de 90 secondes et une durée estimée.",
        ["travail/segments.jsonl"],
        "Chaque passage est écrit dès qu'il est prêt : après une coupure, la transcription repart de là.",
    ),
    (
        "",
        ["transcription-brute.md", "travail/lots/"],
        "Seules les erreurs évidentes sont corrigées. Le reste est marqué, jamais deviné.",
    ),
    (
        "",
        ["texte-redige.md", "resume.md", "corrections.md"],
        "La relecture est faite par Opus, dans un agent qui n'a pas rédigé. Aucun doute n'est tranché ici.",
    ),
    (
        "Dans une page, tu écoutes chaque passage douteux et tu cliques ta réponse, ou « impossible à savoir ». "
        "Obligatoire seulement pour un PDF. Tu peux aussi y écouter tout le cours et corriger le texte.",
        ["corrections.md, avec tes décisions", "travail/ecoute.json"],
        "Claude peut conseiller une réponse, mais ne décide jamais à ta place. "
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
# Exemple inventé, dans la forme demandée par references/redaction.md.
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
    ("resume.md", "liste à puces par partie", False),
    ("corrections.md", "corrections, doutes, écarts, décisions", False),
    ("transcription-brute.md", "sortie de la reconnaissance vocale, jamais modifiée", False),
    ("images/", "une image par diapo", True),
    ("travail/", "données de reprise, audio (toujours gardé) et vidéo", False),
]


def usage(nom):
    """Docstring d'un script. Une ligne de commande : l'appel, puis son explication en dessous."""
    script = SKILL / "scripts" / nom
    blocs = []  # [appel ou None, texte]
    for ligne in ast.get_docstring(ast.parse(script.read_text(encoding="utf-8"))).splitlines():
        nue = ligne.strip()
        if re.match(r"(python )?\d-[\w-]+\.py ", nue):
            # L'explication suit le dernier grand espace, sauf s'il aligne des arguments : <cours>, [--option].
            m = re.match(r"(.*\S) {2,}([^\s<\[].*)", nue)
            blocs.append([re.sub(" +", " ", m[1] if m else nue), m[2] if m else ""])
        elif not nue or nue.startswith("--") or (blocs and blocs[-1][0] and not ligne.startswith(" " * 20)):
            blocs.append([None, nue])
        elif blocs:
            blocs[-1][1] += f" {nue}"
        else:
            blocs.append([None, nue])
    lignes = "".join(
        f"<p>{f'<code>{escape(appel)}</code>' if appel else ''}{escape(texte.strip())}</p>"
        for appel, texte in blocs
        if appel or texte
    )
    return f'<div class="script"><h4>{nom}</h4>{lignes}</div>'


def etapes():
    """Le chemin de haut en bas. Chaque fiche suit son étape : à côté sur grand écran, dessous sur un petit."""
    toutes, blocs = [PREPARER, *ETAPES, LIVRER], []
    for titre, sous_titre, numeros in GROUPES:
        blocs.append(f"<h3>{titre} <small>{sous_titre}</small></h3>")
        blocs += [etape(n, *toutes[n]) for n in numeros]
    rangs = len(GROUPES) + len(toutes)
    return f'<div class="chemin" style="--rangs: {rangs}">{"".join(blocs)}</div>'


def etape(n, titre, roles, scripts):
    toi, produit, garde = DETAILS[n]
    # La notice ne dit pas au lecteur du PDF qu'il a fallu un feu vert ou un mot de passe.
    acteurs = [*roles, *(["humain"] if toi and "humain" not in roles else [])]
    qui = "".join(f'<span class="{a}">{"toi" if a == "humain" else a}</span>' for a in acteurs)
    fichiers = "<br>".join(f"<code>{escape(p)}</code>" for p in produit)
    return f"""<a class="etape" href="#etape-{n}"><b>{n}</b><span>{titre}</span><small>{qui}</small></a>
<div class="fiche carte" id="voir-etape-{n}"{" hidden" if n else ""}><h2>{n}. {titre}</h2>
<div class="roles">{qui_fait_quoi(roles)}</div>
{f'<p class="toi"><b>Toi :</b> {toi}</p>' if toi else ""}
<h3>Ce qui est produit</h3><p>{fichiers}</p>
<h3>Ce qui protège le contenu</h3><p>{garde}</p>
<h3>Scripts de l'étape</h3>{"".join(usage(nom) for nom in scripts.split(", "))}</div>"""


def exemple():
    paragraphes = mettre_en_valeur("".join(f"<p>{p}</p>" for p in REDIGE))
    return f"""<div class="grille deux">
<div class="carte"><h3>1. Ce qui est dit</h3>
<p class="entendu">[1:49:45] Alors euh le <mark>syndrome de l'aïeul</mark>, c'est, c'est rare hein, mais alors là,
le médicament que vous suspectez, vous l'arrêtez tout de suite, vous attendez pas le dermato. Bon, et retenez-le, ça :
fièvre plus bulles sous traitement, urgence.</p></div>
<div class="carte"><h3>2. Ce que montre la diapo</h3>
<div class="diapo"><b>Syndrome de Lyell</b>Réaction cutanée rare et grave<br>Cause : le plus souvent un médicament</div>
<p><mark>l'aïeul</mark> se prononce presque comme <b>Lyell</b>, et la diapo le confirme : l'erreur est évidente,
elle est corrigée et notée.</p></div>
<div class="papier"><h3>3. Ce que tu lis</h3>{paragraphes}</div>
<div class="papier"><h3>4. Dans le résumé</h3><p>• {mettre_en_valeur(RESUME)}</p>
<h3>Et dans les corrections</h3><p>1:49:45 · « syndrome de l'aïeul » devient « syndrome de Lyell » · diapo 112</p></div>
</div>"""


def tableau(titres, lignes):
    tete = "".join(f"<th>{t}</th>" for t in titres)
    corps = "".join(f"<tr><th>{nom}</th>{''.join(f'<td>{c}</td>' for c in cases)}</tr>" for nom, *cases in lignes)
    return f'<div class="large"><table><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table></div>'


def doutes():
    cas = [(*c[:3], '<span class="pastille">toi</span>' if c[3] else "personne, c'est noté") for c in CAS]
    lectures = "".join(
        f'<li class="{"facultatif" if option else ""}"><h3>{titre}</h3>{texte}</li>'
        for titre, texte, option in LECTURES
    )
    encadre = mettre_en_valeur(
        "<p><strong>Doute</strong> : l'intervenant dit « antagoniste partiel », la diapo « agoniste partiel ». "
        "Le cours ne permet pas de trancher.</p>"
    )
    return f"""{tableau(["Ce qui se passe", "Exemple", "Ce que fait Claude", "Qui tranche"], cas)}
<h3>Ce qui précède ta réponse</h3><ol class="lectures">{lectures}</ol>
<p>Un passage reste incompréhensible ? Demande une lecture de plus, avec <code>large-v3</code>.</p>
<p>Le doute reste ? Tu peux le garder. Le PDF le montre alors dans un encadré :</p>
<div class="papier">{encadre}</div>"""


def page():
    credits = lire_json(SKILL / "credits.json")
    style, script = (PAGE.with_name(nom).read_text(encoding="utf-8") for nom in ("style.css", "page.js"))
    sections = [
        (
            "etapes",
            "Étapes",
            "Le chemin d'une vidéo, du lien au document. Clique sur une étape pour lire son détail.",
            '<div class="legende"><span class="ordinateur"><b>ordinateur</b> : un script, sur ta machine</span>'
            '<span class="IA"><b>IA</b> : Claude lit, corrige, rédige</span>'
            '<span class="humain"><b>humain</b> : toi</span></div>' + etapes(),
        ),
        (
            "exemple",
            "Exemple",
            "Un passage, du son au document. "
            "Deux règles priment : ne rien perdre de ce que dit l'intervenant, ne rien ajouter. Exemple inventé.",
            exemple(),
        ),
        ("doutes", "Doutes", "Une dose devinée est pire qu'une dose marquée douteuse.", doutes()),
        (
            "choix",
            "Tes choix",
            "Toutes les questions sont posées en une fois, au début. Voici celles qui changent le plus le résultat.",
            tableau(["", "Au plus simple", "L'autre option"], CHOIX),
        ),
        (
            "pdf",
            "Lire le PDF",
            "Ses parties, dans l'ordre, puis les repères que sa notice explique.",
            f'<ol class="pages">{"".join(f"<li><b>{t}</b>{d}</li>" for t, d in PARTIES_PDF)}</ol>'
            f'<h3>Les repères</h3><div class="reperes">{reperes([*REPERES, REPERE_ORAL])}</div>'
            "<h3>Ce que la notice rappelle à chaque lecteur</h3>"
            f"<ul>{''.join(f'<li>{point}</li>' for point in A_SAVOIR)}</ul>",
        ),
        (
            "donnees",
            "Confidentialité",
            "Ce qui sort de ta machine, à vérifier avec l'accord de l'intervenant avant de commencer.",
            '<div class="grille">'
            + "".join(f'<div class="carte {c}"><h3>{t}</h3><p>{d}</p></div>' for t, c, d in CIRCULATION)
            + "</div>",
        ),
        (
            "fichiers",
            "Fichiers",
            "Le dossier de travail d'un cours. En gras et en couleur, ce qui est aussi copié dans le dossier final.",
            '<dl class="arbre carte">'
            + "".join(
                f'<dt class="{"final" if final else ""}"><code>{nom}</code></dt><dd>{role}</dd>'
                for nom, role, final in ARBRE
            )
            + "</dl>",
        ),
    ]
    liens = "".join(f'<a href="#{ancre}">{titre}</a>' for ancre, titre, _, _ in sections)
    corps = "".join(
        f'<section id="voir-{ancre}"{" hidden" if rang else ""}><h2>{titre}</h2>'
        f'<p class="intro">{intro}</p>{contenu}</section>'
        for rang, (ancre, titre, intro, contenu) in enumerate(sections)
    )
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{credits["outil"]} : comment ça marche</title>
<style>{style}</style>
</head>
<body>
<header><h1>D'une vidéo de cours à un document qu'on peut relire</h1>
<p class="intro">Le skill {credits["outil"]} transcrit la vidéo sur ta machine. Claude la rédige avec les images
des diapos, et te demande de trancher ce qui reste douteux.</p></header>
<nav aria-label="Sections"><div>{liens}</div></nav>
<main>{corps}</main>
<footer>Version {credits["version"]} · licence {credits["licence"]} · <a href="{credits["depot"]}">code source et
installation</a><br>Page écrite par <code>docs/generer.py</code> : ne pas la modifier à la main.</footer>
<script>{script}</script>
</body>
</html>
"""
    # Un guillemet ne reste pas seul en bout de ligne.
    return html.replace("« ", "«\u00a0").replace(" »", "\u00a0»")


if __name__ == "__main__":
    PAGE.write_text(page(), encoding="utf-8", newline="\n")
    print(PAGE)
