"""La notice, dernière page du PDF : comment le document a été fait, comment le lire."""

from mise_en_forme.markdown_en_html import icone
from mise_en_forme.mots_des_encadres import ENCADRES
from pdf.balises import texte
from pdf.bilans import bilans
from pdf.etapes import ETAPES
from pdf.reperes import A_SAVOIR, REPERE_ORAL, REPERES


def notice(cours, credits):
    """Dernière page : à gauche ce que l'outil fait toujours, à droite ce qui s'est passé pour ce document."""
    lignes = []
    for n, ((titre, roles, scripts), ici) in enumerate(zip(ETAPES, bilans(cours, credits)), 1):
        lignes.append(
            f'<div class="n">{n}</div>'
            f'<div class="fixe"><h4>{titre}</h4>{qui_fait_quoi(roles)}<code>{scripts}</code></div>'
            f'<div class="ici">{ici}</div>'
        )
    oral = [REPERE_ORAL] if any(d.get("image") for d in cours.diapos) else []
    return f"""<section class="notice" id="notice"><h2 class="section">Notice : comment ce document a été fait</h2>
<p class="chapeau">Ce PDF vient d'un enregistrement, transcrit puis rédigé avec {texte(credits["outil"])}, un skill
pour Claude Code. À gauche, ce que l'outil fait pour tous les documents. À droite, ce qui s'est passé pour celui-ci.</p>
<div class="etapes"><div class="tete"></div><div class="tete">Les étapes, qui fait quoi, les scripts</div>
<div class="tete ici">Pour ce document</div>{"".join(lignes)}</div>
<h3>Lire les repères</h3>
<div class="reperes">{reperes(REPERES + oral)}</div>
<h3>Ce qu'il faut savoir</h3>
<ul>{"".join(f"<li>{point}</li>" for point in A_SAVOIR)}</ul></section>"""


def qui_fait_quoi(roles):
    return "".join(f'<p class="{qui}"><b>{qui}</b> : {fait}</p>' for qui, fait in roles.items())


def reperes(liste):
    icones = set(ENCADRES.values())
    return "".join(f"<div><span>{icone(s) if s in icones else s}</span><p>{sens}</p></div>" for s, sens in liste)
