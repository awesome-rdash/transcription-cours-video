"""Trouver la page du support qui correspond à chaque capture."""

from phase1.diapos.retirer_bandes_noires import sans_bandes

TAILLE = (320, 180)  # images comparées
SEUIL = 0.9  # ressemblance (corrélation, 1 = identique) pour prendre la page d'office
PROPOSE = 0.5  # en dessous, aucune page ne correspond
MARGE = 0.03  # avance minimale sur la deuxième page
RETOUCHE = 10  # écart de gris moyen d'un carré de 10 pixels : quelque chose diffère à cet endroit
# shortcut: une diapo par page, projetée en plein cadre ;
# découper les pages si des supports à plusieurs diapos par page arrivent.


def reduite(image):
    """Petite image grise et floue : la compression de la vidéo ne compte plus."""
    import numpy as np
    from PIL import ImageFilter

    return np.asarray(image.convert("L").resize(TAILLE).filter(ImageFilter.GaussianBlur(1.5)), np.float32)


def au_format(image, rapport):
    """Capture sans ses bandes. Si le format diffère encore de la page, garde le centre."""
    image = sans_bandes(image.convert("RGB"))
    largeur, hauteur = image.size
    if abs(largeur / hauteur / rapport - 1) < 0.03:
        return image
    l2, h2 = min(largeur, round(hauteur * rapport)), min(hauteur, round(largeur / rapport))
    return image.crop(((largeur - l2) // 2, (hauteur - h2) // 2, (largeur + l2) // 2, (hauteur + h2) // 2))


def ressemblances(capture, pages):
    """Corrélation avec chaque page, avec puis sans le décor commun, la plus basse des deux.

    Avec le décor, toutes les pages d'un même modèle se ressemblent ; sans lui, toutes les images sombres.
    """
    import numpy as np

    def correlation(a, b):
        a, b = a - a.mean(), b - b.mean()
        norme = float(np.sqrt((a * a).sum() * (b * b).sum()))
        return float((a * b).sum()) / norme if norme > 1 else 0.0

    decor = np.median(pages, axis=0) if len(pages) >= 5 else np.zeros_like(capture)
    return [min(correlation(capture, p), correlation(capture - decor, p - decor)) for p in pages]


def retouche(capture, page):
    """Plus grand écart local : annotation, contenu modifié ou pas encore affiché, caméra."""
    import numpy as np

    ecart = np.abs((capture - np.median(capture)) - (page - np.median(page)))
    return float(ecart.reshape(18, 10, 32, 10).mean(axis=(1, 3)).max())


def apparier(captures, pages):
    """Pour chaque capture : None, ou (indice de la page, note, sûre ou non)."""
    choix = []
    for c in captures:
        notes = ressemblances(c, pages)
        k, *autres = sorted(range(len(pages)), key=lambda k: -notes[k])
        if notes[k] < PROPOSE:
            choix.append(None)
            continue
        nette = not autres or notes[k] - notes[autres[0]] >= MARGE
        choix.append((k, notes[k], notes[k] >= SEUIL and nette and retouche(c, pages[k]) < RETOUCHE))
    return choix
