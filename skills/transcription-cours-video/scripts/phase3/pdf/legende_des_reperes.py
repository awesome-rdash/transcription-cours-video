"""Le sens des signes et des encadrés, en tête du texte rédigé."""

from mise_en_forme.markdown_en_html import icone


def legende(pivot):
    """Sans image de diapo, la distinction oral / diapo n'a pas de sens. ⚠ ne sert que s'il reste un point ouvert."""
    avec_oral = any(d["image"] for d in pivot["diapos"])
    return f'<div class="reperes">{reperes(pivot, avec_oral, pivot["etat"]["points_ouverts"])}</div>'


def reperes(pivot, avec_oral=True, points_ouverts=0):
    explications = pivot["explications"]
    # Un ancien mot se reconnaît encore, mais ne s'explique plus.
    lignes = [(icone(r["genre"]), r["sens"]) for r in pivot["reperes"] if not r.get("ancien")]
    lignes += [("<b>G</b>", explications["gras"])]
    lignes += [("⚠", "À vérifier dans la vidéo.")] if points_ouverts else []
    oral = explications["repere_oral"]
    lignes += [(oral["signe"], oral["sens"])] if avec_oral else []
    return "".join(f"<div><span>{signe}</span><p>{sens}</p></div>" for signe, sens in lignes)
