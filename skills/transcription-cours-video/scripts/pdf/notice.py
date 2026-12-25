"""La notice, dernière page du PDF : comment le document a été fait, comment le lire."""

from mise_en_forme.markdown_en_html import icone
from pdf.balises import texte
from pdf.bilans import bilans
from pdf.etapes import ETAPES
from pdf.sections import SECTIONS


def notice(cours, credits, profil):
    """Dernière page : à gauche ce que l'outil fait toujours, à droite ce qui s'est passé pour ce document."""
    lignes = []
    for n, ((titre, roles, scripts), ici) in enumerate(zip(ETAPES, bilans(cours, credits)), 1):
        lignes.append(
            f'<div class="n">{n}</div>'
            f'<div class="fixe"><h4>{titre}</h4>{qui_fait_quoi(roles)}<code>{scripts}</code></div>'
            f'<div class="ici">{ici}</div>'
        )
    avec_oral = any(d.get("image") for d in cours.diapos)
    return f"""<section class="notice" id="notice"><h2 class="section">Notice : comment ce document a été fait</h2>
<p class="chapeau">Ce PDF vient d'un enregistrement, transcrit puis rédigé avec {texte(credits["outil"])}, un skill
pour Claude Code. À gauche, ce que l'outil fait pour tous les documents. À droite, ce qui s'est passé pour celui-ci.</p>
<div class="etapes"><div class="tete"></div><div class="tete">Les étapes, qui fait quoi, les scripts</div>
<div class="tete ici">Pour ce document</div>{"".join(lignes)}</div>
<h3>Lire les repères</h3>
<div class="reperes">{reperes(profil, avec_oral)}</div>
<h3>Ce qu'il faut savoir</h3>
<ul>{a_savoir(profil)}</ul></section>"""


def qui_fait_quoi(roles):
    return "".join(f'<p class="{qui}"><b>{qui}</b> : {fait}</p>' for qui, fait in roles.items())


def reperes(profil, avec_oral=True):
    lignes = [(icone(genre), sens) for genre, sens in profil.reperes] + [("<b>G</b>", profil.gras)]
    lignes += [profil.repere_oral] if avec_oral else []
    return "".join(f"<div><span>{signe}</span><p>{sens}</p></div>" for signe, sens in lignes)


def a_savoir(profil):
    """Un profil écrit {corrections} pour citer cette partie du PDF : son titre est dans sections.py."""
    return "".join(f"<li>{point.format(**SECTIONS)}</li>" for point in profil.a_savoir)
