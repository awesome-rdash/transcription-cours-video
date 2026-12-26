"""Documentation visuelle du skill : écrit docs/index.html.

<python de l'environnement du skill> docs/generer.py

Les étapes viennent de la notice du PDF (scripts/phase3/pdf/), les repères et les avertissements du profil de règles
(regles/cours-ifsi/profil.json), l'usage des scripts de leur docstring. Le reste est dans textes.py.
Un test vérifie que index.html est à jour.
"""

import ast
import re
import sys
from html import escape
from pathlib import Path

PAGE = Path(__file__).with_name("index.html")
SKILL = PAGE.parents[1] / "skills" / "transcription-cours-video"
sys.path.insert(0, str(SKILL / "scripts"))

from textes import (  # noqa: E402
    ARBRE,
    CAS,
    CHOIX,
    CIRCULATION,
    DETAILS,
    GROUPES,
    LECTURES,
    LIVRER,
    PARTIES_PDF,
    PREPARER,
    REDIGE,
    RESUME,
)

from mise_en_forme.markdown_en_html import mettre_en_valeur  # noqa: E402
from mise_en_forme.mention_sans_decision import SANS_DECISION  # noqa: E402
from phase2b.pivot.assembler_pivot import explications_du_profil  # noqa: E402
from phase3.pdf.etapes_du_skill import ETAPES  # noqa: E402
from phase3.pdf.legende_des_reperes import reperes  # noqa: E402
from phase3.pdf.notice_du_pdf import a_savoir, qui_fait_quoi  # noqa: E402
from socle.fichiers_de_donnees import lire_json  # noqa: E402
from texte_de_travail.profil_de_regles import profil_du_cours  # noqa: E402

PROFIL = profil_du_cours({})  # celui par défaut
EXPLICATIONS = explications_du_profil(PROFIL)


def usage(nom):
    """Docstring d'un script. Une ligne de commande : l'appel, puis son explication en dessous."""
    script = SKILL / "scripts" / nom
    blocs = []  # [appel ou None, texte]
    for ligne in ast.get_docstring(ast.parse(script.read_text(encoding="utf-8"))).splitlines():
        nue = ligne.strip()
        if re.match(r"(python )?\d[abc]?-[\w-]+\.py ", nue):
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
    phase = scripts.partition("-")[0]
    # La notice ne dit pas au lecteur du PDF qu'il a fallu un feu vert ou un mot de passe.
    acteurs = [*roles, *(["humain"] if toi and "humain" not in roles else [])]
    qui = "".join(f'<span class="{a}">{"toi" if a == "humain" else a}</span>' for a in acteurs)
    fichiers = "<br>".join(f"<code>{escape(p)}</code>" for p in produit)
    return f"""<a class="etape" href="#etape-{n}"><b>{phase}</b><span>{titre}</span><small>{qui}</small></a>
<div class="fiche carte" id="voir-etape-{n}"{" hidden" if n else ""}><h2>{phase}. {titre}</h2>
<div class="roles">{qui_fait_quoi(roles)}</div>
{f'<p class="toi"><b>Toi :</b> {toi}</p>' if toi else ""}
<h3>Ce qui est produit</h3><p>{fichiers}</p>
<h3>Ce qui protège le contenu</h3><p>{garde}</p>
<h3>Scripts de l'étape</h3>{"".join(usage(nom) for nom in scripts.split(", "))}</div>"""


def exemple():
    paragraphes = mettre_en_valeur("".join(f"<p>{p}</p>" for p in REDIGE), PROFIL.encadres)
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
<div class="papier"><h3>4. Dans le résumé</h3><p>• {mettre_en_valeur(RESUME, PROFIL.encadres)}</p>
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
        "<p><strong>Écart</strong> : mal entendu : <strong>antagoniste partiel</strong>.\n"
        "Diapo 14 : <strong>agoniste partiel</strong>.\nDoute maintenu : le passage est inaudible.</p>",
        PROFIL.encadres,
    )
    ecart = mettre_en_valeur(
        "<p><strong>Écart</strong> : à l'oral : <strong>5 mg</strong>.\nCollège des enseignants, Titre du référentiel, "
        "2023, p. 12 : <strong>10 mg</strong>.\nRetenu par Camille : <strong>5 mg</strong>, conforme à l'oral.</p>",
        PROFIL.encadres,
    )
    ouvert = mettre_en_valeur(
        "<p><strong>Écart</strong> : à l'oral : <strong>acide folinique</strong>.\n"
        f"Polycopié p. 3 : <strong>acide folique</strong>.\n{SANS_DECISION}</p>",
        PROFIL.encadres,
    )
    return f"""{tableau(["Ce qui se passe", "Exemple", "Ce que fait Claude", "Qui tranche"], cas)}
<h3>Ce qui précède ta réponse</h3><ol class="lectures">{lectures}</ol>
<p>Un passage reste incompréhensible ? Demande une lecture de plus, avec <code>large-v3</code>.</p>
<p>Le doute reste ? Tu peux le garder. Le PDF le montre alors dans un encadré :</p>
<div class="papier">{encadre}</div>
<p>Tu as tranché, mais une source externe dit autre chose sur un fait ? Le texte le montre aussi (exemple inventé) :</p>
<div class="papier">{ecart}</div>
<p>Tu veux lire avant de trancher ? Demande une version provisoire. Chaque page le dit, et montre ce qui t'attend :</p>
<div class="papier">{ouvert}</div>"""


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
            "Ses parties, dans l'ordre, puis les repères expliqués en tête du texte rédigé.",
            f'<ol class="pages">{"".join(f"<li><b>{t}</b>{d}</li>" for t, d in PARTIES_PDF)}</ol>'
            f'<h3>Les repères</h3><div class="reperes">{reperes(EXPLICATIONS)}</div>'
            "<h3>Ce que la notice rappelle à chaque lecteur</h3>"
            f"<ul>{a_savoir(EXPLICATIONS)}</ul>",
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
            "En gras et en couleur, le dossier d'export : ce que tu lis et ce que tu donnes. "
            "Ensuite, le dossier de travail.",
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
