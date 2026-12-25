"""Le titre d'une diapo dans le PDF et dans le fichier des cartes : son numéro, sa page du support, son moment."""

from pathlib import Path

from socle.horodatages_affiches import hms


def est_un_passage(diapo):
    """Une vidéo sans diapo est coupée en tranches de dix minutes, que la phase 2 nomme « Partie 2 »."""
    return not diapo["image"] and diapo["titre"] == f"Partie {diapo['n']}"


def page_sure(diapo):
    support = diapo["support"] or {}
    return support["page"] if support.get("page_sure") else None


def plusieurs_supports(pivot):
    """Vrai si « support p. 12 » ne dirait pas de quel fichier."""
    cites = {d["support"]["fichier"] for d in pivot["diapos"] if d["support"]}
    return len(cites | {Path(f).name for f in pivot["fichiers"].get("support", [])}) > 1


def titre_dans_le_pdf(diapo, nommer_le_support):
    if est_un_passage(diapo):
        return f"Passage {diapo['n']} ({hms(diapo['debut'])})"
    page, titre = page_sure(diapo), f" : {diapo['titre']}" if diapo["titre"] else ""
    support = diapo["support"]["fichier"] if page and nommer_le_support else "support"
    return f"Diapo {diapo['n']}{f', {support} p. {page}' if page else ''}{titre} ({hms(diapo['debut'])})"


def titre_dans_les_cartes(diapo):
    """Sans la page : elle est dans le repère, au-dessus."""
    if est_un_passage(diapo):
        return f"Partie {diapo['n']} ({hms(diapo['debut'])})"
    titre = f" : {diapo['titre']}" if diapo["titre"] else ""
    return f"Diapo {diapo['n']} ({hms(diapo['debut'])}){titre}"
