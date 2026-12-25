"""Le cours rédigé, en un seul texte : la légende, puis chaque diapo avec son image."""

import re

from mise_en_forme.titre_de_diapo import titre_diapo


def cours_redige(pivot):
    texte = "\n\n".join(m for d in pivot["diapos"] for m in morceaux(d)) + "\n"
    return legende(pivot, texte) + texte


def morceaux(diapo):
    yield from (f"## {titre}" for titre in diapo["parties"])
    yield f"### {titre_diapo(diapo)}"
    if diapo["image"]:
        # Un crochet dans le titre couperait le texte de l'image.
        titre = re.sub(r"[][]", "", diapo["titre"] or f"Diapo {diapo['n']}")
        yield f"![{titre}]({diapo['image']})"
    if diapo["texte"]:
        yield diapo["texte"]


def legende(pivot, texte):
    """Explique seulement les marques qui servent dans ce texte."""
    lignes, legendes = [], pivot["explications"]["legendes"]
    # Sans image de diapo, la distinction oral / diapo n'a pas de sens.
    if any(d["image"] for d in pivot["diapos"]):
        lignes.append(legendes["oral"])
    if "**" in texte:
        lignes.append(legendes["valeur"])
    if pivot["etat"]["points_ouverts"]:
        lignes.append("⚠ : à vérifier dans la vidéo.")
    encadres = {r["genre"]: f"**{r['mot']}**" for r in pivot["reperes"]}
    lignes += [legendes[genre] for genre in ("doute", "ecart") if encadres[genre] in texte]
    return "".join(f"{x}\n\n" for x in lignes)
