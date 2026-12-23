"""Repérer les changements d'image : les plages où l'écran reste stable."""

ECART = 25  # un pixel a changé au-delà de cet écart de gris (0-255)
SEUIL = 0.04  # part de pixels changés pour parler d'une autre image
DUREE_MIN = 4  # secondes ; en dessous c'est une transition


def changes(a, b):
    import numpy as np

    return np.abs(a.astype(np.int16) - b.astype(np.int16)) > ECART


def hors_bandes(vignettes):
    """Exclut lignes et colonnes toujours noires.

    Comptées comme contenu, les bandes feraient paraître pareilles deux diapos différentes.
    """
    import numpy as np

    clair = np.max(vignettes, axis=0) > 24
    zone = np.outer(clair.any(1), clair.any(0))
    return zone if zone.any() else np.ones_like(zone)


def zone_fixe(vignettes):
    """Exclut les bandes et ce qui bouge sans arrêt, comme la caméra de l'intervenant dans un coin."""
    import numpy as np

    utile = hors_bandes(vignettes)
    if len(vignettes) < 20:
        return utile
    mouvement = np.zeros(vignettes[0].shape, np.int32)
    for a, b in zip(vignettes, vignettes[1:]):
        mouvement += np.abs(a.astype(np.int16) - b.astype(np.int16)) > 8
    fixe = mouvement < 0.3 * (len(vignettes) - 1)
    return fixe & utile if (fixe & utile).mean() > 0.2 else utile


def detecter(vignettes, temps, seuil=SEUIL):
    """Plages stables [(debut, indice de la dernière vignette)], transitions retirées."""
    fixe = zone_fixe(vignettes)

    def change(i):
        return changes(vignettes[i - 1], vignettes[i])[fixe].mean() > seuil

    coupes = [0] + [i for i in range(1, len(vignettes)) if change(i)]
    plages = [(a, b - 1) for a, b in zip(coupes, coupes[1:] + [len(vignettes)])]
    diapos, attente = [], None
    for a, b in plages:
        fin = temps[b + 1] if b + 1 < len(temps) else temps[b]
        if fin - temps[a] < DUREE_MIN:
            attente = temps[a] if attente is None else attente
            continue
        diapos.append((temps[a] if attente is None else attente, b))
        attente = None
    if attente is not None and not diapos:
        diapos.append((temps[0], len(vignettes) - 1))
    return diapos, fixe
