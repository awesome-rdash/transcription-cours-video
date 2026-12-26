"""La notice, après la fiche technique : comment le document a été fait."""

from phase3.pdf.briques_html import texte
from phase3.pdf.etapes_du_skill import ETAPES
from phase3.pdf.sections_du_pdf import SECTIONS


def notice(pivot, credits):
    """La même pour tous les documents : ce qui est propre à celui-ci est dans la fiche technique."""
    lignes = "".join(
        f'<div class="n">{n}</div><div><h4>{titre}</h4>{qui_fait_quoi(roles)}<code>{scripts}</code></div>'
        for n, (titre, roles, scripts) in enumerate(ETAPES, 1)
    )
    return f"""<section class="notice" id="notice"><h2 class="section">Notice : comment ce document a été fait</h2>
<p class="chapeau">Ce PDF vient d'un enregistrement, transcrit puis rédigé avec {texte(credits["outil"])}, un skill
pour Claude Code. Voici les étapes, qui fait quoi, et les scripts.</p>
<div class="etapes">{lignes}</div>
<h3>Ce qu'il faut savoir</h3>
<ul>{a_savoir(pivot)}</ul></section>"""


def qui_fait_quoi(roles):
    return "".join(f'<p class="{qui}"><b>{qui}</b> : {fait}</p>' for qui, fait in roles.items())


def a_savoir(pivot):
    """Un profil écrit {corrections} pour citer cette partie du PDF : son titre est dans sections_du_pdf.py."""
    return "".join(f"<li>{point.format(**SECTIONS)}</li>" for point in pivot["explications"]["a_savoir"])
