"""Les extraits de vidéos dont un cours est fait : d'où vient chaque morceau."""

from socle.horodatages_affiches import hms


def origines(infos):
    """[(titre affiché de la vidéo, son lien, ses minutes et leur place dans le cours)], dans l'ordre du cours."""
    morceaux, place = [], 0
    for e in infos.get("extraits") or []:
        minutes = f"de {hms(e['debut'])} à {hms(e['fin'])}, ici à partir de {hms(place)}"
        morceaux.append((e["titre"], e.get("lien"), minutes))
        place += e["fin"] - e["debut"]
    return morceaux
