"""La notice, dernière page du PDF : comment le document a été fait, comment le lire."""

from mise_en_forme.markdown_en_html import icone
from phase3.pdf.bilans_de_la_notice import bilans
from phase3.pdf.briques_html import texte
from phase3.pdf.etapes_du_skill import ETAPES
from phase3.pdf.sections_du_pdf import SECTIONS


def notice(pivot, credits):
    """Dernière page : à gauche ce que l'outil fait toujours, à droite ce qui s'est passé pour ce document."""
    lignes = []
    for n, ((titre, roles, scripts), ici) in enumerate(zip(ETAPES, bilans(pivot, credits)), 1):
        lignes.append(
            f'<div class="n">{n}</div>'
            f'<div class="fixe"><h4>{titre}</h4>{qui_fait_quoi(roles)}<code>{scripts}</code></div>'
            f'<div class="ici">{ici}</div>'
        )
    avec_oral = any(d["image"] for d in pivot["diapos"])
    return f"""<section class="notice" id="notice"><h2 class="section">Notice : comment ce document a été fait</h2>
<p class="chapeau">Ce PDF vient d'un enregistrement, transcrit puis rédigé avec {texte(credits["outil"])}, un skill
pour Claude Code. À gauche, ce que l'outil fait pour tous les documents. À droite, ce qui s'est passé pour celui-ci.</p>
<div class="etapes"><div class="tete"></div><div class="tete">Les étapes, qui fait quoi, les scripts</div>
<div class="tete ici">Pour ce document</div>{"".join(lignes)}</div>
<h3>Lire les repères</h3>
<div class="reperes">{reperes(pivot, avec_oral)}</div>
<h3>Ce qu'il faut savoir</h3>
<ul>{a_savoir(pivot)}</ul></section>"""


def qui_fait_quoi(roles):
    return "".join(f'<p class="{qui}"><b>{qui}</b> : {fait}</p>' for qui, fait in roles.items())


def reperes(pivot, avec_oral=True):
    explications = pivot["explications"]
    # Un ancien mot se reconnaît encore, mais ne s'explique plus.
    lignes = [(icone(r["genre"]), r["sens"]) for r in pivot["reperes"] if not r.get("ancien")]
    lignes += [("<b>G</b>", explications["gras"])]
    oral = explications["repere_oral"]
    lignes += [(oral["signe"], oral["sens"])] if avec_oral else []
    return "".join(f"<div><span>{signe}</span><p>{sens}</p></div>" for signe, sens in lignes)


def a_savoir(pivot):
    """Un profil écrit {corrections} pour citer cette partie du PDF : son titre est dans sections_du_pdf.py."""
    return "".join(f"<li>{point.format(**SECTIONS)}</li>" for point in pivot["explications"]["a_savoir"])
