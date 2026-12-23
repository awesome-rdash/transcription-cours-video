"""Images des diapos : bandes noires et planches de contrôle. Utilisé à l'étape 2."""

from commun import hms


def sans_bandes(image):
    """Retire les bandes noires. Une diapo à fond noir est laissée entière : ses bords ne sont pas nets."""
    clair = image.convert("L").point(lambda v: 255 if v > 24 else 0)
    boite = clair.getbbox()
    if not boite or boite == (0, 0, *image.size):
        return image
    net = clair.crop(boite)
    droite, bas = net.size
    contours = ((0, 0, 1, bas), (droite - 1, 0, droite, bas), (0, 0, droite, 1), (0, bas - 1, droite, bas))
    bords = [net.crop(b) for b in contours]
    nets = all(b.histogram()[255] > 0.5 * b.width * b.height for b in bords)
    return image.crop(boite) if nets else image


def planches(dossier, diapos):
    """Planches de 9 diapos numérotées : une seule image à lire pour donner les titres."""
    from PIL import Image, ImageDraw, ImageFont

    for ancienne in (dossier / "travail").glob("planche-*.png"):
        ancienne.unlink()
    a_voir = [d for d in diapos if d["image"]]
    faites = []
    for i in range(0, len(a_voir), 9):
        planche = Image.new("RGB", (1560, 980), "white")
        dessin = ImageDraw.Draw(planche)
        for k, d in enumerate(a_voir[i : i + 9]):
            x, y = k % 3 * 520, k // 3 * 326
            with Image.open(dossier / d["image"]) as im:
                im = im.convert("RGB")
                im.thumbnail((512, 290))
                planche.paste(im, (x + 4, y + 30))
            dessin.text((x + 6, y + 4), f"{d['n']}   {hms(d['debut'])}", fill="red", font=ImageFont.load_default(20))
        chemin = dossier / "travail" / f"planche-{i // 9 + 1:02d}.png"
        planche.save(chemin)
        faites.append(chemin.name)
    return faites
