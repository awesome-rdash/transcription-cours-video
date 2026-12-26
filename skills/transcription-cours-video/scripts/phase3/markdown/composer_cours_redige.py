"""Le cours rédigé, en un seul texte : chaque diapo avec son image et ses points à trancher."""

import re

from phase3.diapos_exportees.choisir_diapos_exportees import diapos_exportees
from phase3.diapos_exportees.titrer_diapo_exportee import plusieurs_supports, titre_dans_le_pdf
from phase3.markdown.encadrer_points_ouverts import encadrer_points


def cours_redige(pivot):
    mot_ecart = next(r["mot"] for r in pivot["reperes"] if r["genre"] == "ecart")
    diapos, nommer = diapos_exportees(pivot["diapos"]), plusieurs_supports(pivot)
    return "\n\n".join(m for d in diapos for m in morceaux(d, mot_ecart, nommer)) + "\n"


def morceaux(diapo, mot_ecart, nommer_le_support):
    yield from (f"## {titre}" for titre in diapo["parties"])
    yield f"### {titre_dans_le_pdf(diapo, nommer_le_support)}"
    if diapo["image"]:
        # Un crochet dans le titre couperait le texte de l'image.
        titre = re.sub(r"[][]", "", diapo["titre"] or f"Diapo {diapo['n']}")
        yield f"![{titre}]({diapo['image']})"
    if texte := encadrer_points(diapo, mot_ecart):
        yield texte
