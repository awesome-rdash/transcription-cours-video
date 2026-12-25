"""Le cours rédigé, en un seul texte : la légende, puis chaque diapo avec son image et ses points à trancher."""

import re

from mise_en_forme.titre_de_diapo import titre_diapo
from phase3.markdown.encadrer_points_ouverts import encadrer_points


def cours_redige(pivot):
    mot_ecart = next(r["mot"] for r in pivot["reperes"] if r["genre"] == "ecart")
    texte = "\n\n".join(m for d in pivot["diapos"] for m in morceaux(d, mot_ecart)) + "\n"
    return legende(pivot, texte, mot_ecart) + texte


def morceaux(diapo, mot_ecart):
    yield from (f"## {titre}" for titre in diapo["parties"])
    yield f"### {titre_diapo(diapo)}"
    if diapo["image"]:
        # Un crochet dans le titre couperait le texte de l'image.
        titre = re.sub(r"[][]", "", diapo["titre"] or f"Diapo {diapo['n']}")
        yield f"![{titre}]({diapo['image']})"
    if texte := encadrer_points(diapo, mot_ecart):
        yield texte


def legende(pivot, texte, mot_ecart):
    """Explique seulement les marques qui servent dans ce texte."""
    lignes, legendes = [], pivot["explications"]["legendes"]
    # Sans image de diapo, la distinction oral / diapo n'a pas de sens.
    if any(d["image"] for d in pivot["diapos"]):
        lignes.append(legendes["oral"])
    if "**" in texte:
        lignes.append(legendes["valeur"])
    if pivot["etat"]["points_ouverts"]:
        lignes.append("⚠ : à vérifier dans la vidéo.")
    if f"**{mot_ecart}**" in texte:
        lignes.append(legendes["ecart"])
    return "".join(f"{x}\n\n" for x in lignes)
