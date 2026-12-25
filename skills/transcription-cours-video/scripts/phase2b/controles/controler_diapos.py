"""Contrôle des diapos : toutes citées, une fois, dans l'ordre, avec leur image."""


def controler_diapos(c, vues):
    """Chaque diapo est citée une fois, dans l'ordre, et son image existe."""
    problemes = []
    attendues = [d["n"] for d in c.diapos]
    if vues != attendues:
        manque = sorted(set(attendues) - set(vues))
        trop = sorted({n for n in vues if vues.count(n) > 1 or n not in attendues})
        if manque or trop:
            problemes.append(f"diapos : manquantes {manque}, en trop {trop}")
        else:
            problemes.append("diapos dans le désordre")
    images = [d["image"] for d in c.diapos if d.get("image")]
    return problemes + [f"image absente : {i}" for i in images if not (c.dossier / i).exists()]
