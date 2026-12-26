"""La notice, après la fiche technique : comment le document a été fait."""

from pdf.balises import texte
from pdf.etapes import ETAPES
from pdf.reperes import A_SAVOIR


def notice(credits):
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
<ul>{"".join(f"<li>{point}</li>" for point in A_SAVOIR)}</ul></section>"""


def qui_fait_quoi(roles):
    return "".join(f'<p class="{qui}"><b>{qui}</b> : {fait}</p>' for qui, fait in roles.items())
