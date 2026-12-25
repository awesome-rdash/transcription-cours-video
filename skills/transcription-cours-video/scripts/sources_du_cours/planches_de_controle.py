"""Planches de contrôle : les diapos numérotées, à lire pour donner les titres."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from socle.horodatages_affiches import hms


def planches(dossier, diapos):
    """Planches de 9 diapos numérotées : une seule image à lire pour donner les titres."""
    from PIL import Image, ImageDraw, ImageFont

    chemins = chemins_du_cours(dossier)
    for ancienne in chemins.sources.glob("planche-*.png"):
        ancienne.unlink()
    a_voir = [d for d in diapos if d["image"]]
    faites = []
    for i in range(0, len(a_voir), 9):
        planche = Image.new("RGB", (1560, 980), "white")
        dessin = ImageDraw.Draw(planche)
        for k, d in enumerate(a_voir[i : i + 9]):
            x, y = k % 3 * 520, k // 3 * 326
            with Image.open(chemins.dossier / d["image"]) as im:
                im = im.convert("RGB")
                im.thumbnail((512, 290))
                planche.paste(im, (x + 4, y + 30))
            dessin.text((x + 6, y + 4), f"{d['n']}   {hms(d['debut'])}", fill="red", font=ImageFont.load_default(20))
        chemin = chemins.sources / f"planche-{i // 9 + 1:02d}.png"
        planche.save(chemin)
        faites.append(chemin.name)
    return faites
