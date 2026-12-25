"""Reconnaître une même diapo montrée deux fois, ou complétée par une animation."""

from phase1.diapos.detecter_changements_image import ECART, changes, hors_bandes

PERTE = 0.12  # part du contenu qui peut disparaître sur une même diapo


def meme_diapo(a, b, fixe=None):
    """Vrai si b montre a, éventuellement complétée : une animation ajoute, elle n'efface pas."""
    import numpy as np

    fixe = hors_bandes([a, b]) if fixe is None else fixe
    fond, fond_b = (int(np.bincount(x[fixe].ravel(), minlength=256).argmax()) for x in (a, b))
    if abs(fond - fond_b) > ECART:
        return False
    encre = (np.abs(a.astype(np.int16) - fond) > ECART) & fixe
    if not encre.any():
        return not changes(a, b)[fixe].any()
    return bool(changes(a, b)[encre].mean() <= PERTE)


def meme_texte(a, b):
    """Sans image : même titre (ou titre absent) et texte repris en entier."""
    ta, tb = (a.get("titre") or "").strip(), (b.get("titre") or "").strip()
    xa, xb = " ".join((a.get("texte") or "").split()), " ".join((b.get("texte") or "").split())
    return (ta == tb and xa in xb) or (not tb and not xb)


def titres_differents(a, b):
    """Une seule dose change parfois entre deux diapos : le titre les sépare mieux que l'image."""
    ta, tb = (" ".join((x.get("titre") or "").split()).casefold() for x in (a, b))
    return bool(ta and tb and ta != tb)


def dedoublonner(diapos, pareil):
    """Garde le début de la première version et le contenu de la dernière, la plus complète."""
    gardees = []
    for d in diapos:
        if gardees and pareil(gardees[-1], d):
            ancienne = gardees[-1]
            rempli = {k: v for k, v in d.items() if v is not None and not (isinstance(v, str) and not v)}
            gardees[-1] = {**ancienne, **rempli, "debut": ancienne["debut"]}
        else:
            gardees.append(dict(d))
    return gardees
