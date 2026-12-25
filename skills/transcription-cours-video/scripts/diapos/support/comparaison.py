"""Planches de contrôle du support : chaque capture à côté de sa page."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours


def comparer(dossier, diapos):
    """Planches de contrôle : à gauche la capture, à droite la page. Les pages seulement proposées d'abord."""
    from PIL import Image, ImageDraw, ImageFont

    sources = chemins_du_cours(dossier).sources
    for ancienne in sources.glob("support-*.png"):
        ancienne.unlink()
    faites = []
    diapos = sorted(diapos, key=lambda d: (d["support"]["pris"] == "page", d["n"]))
    for i in range(0, len(diapos), 8):
        planche = Image.new("RGB", (1560, 1240), "white")
        dessin = ImageDraw.Draw(planche)
        for k, d in enumerate(diapos[i : i + 8]):
            x, y, s = k % 2 * 785, k // 2 * 310, d["support"]
            for decalage, chemin in ((0, s["capture"]), (386, s["image"])):
                with Image.open(dossier / chemin) as im:
                    im = im.convert("RGB")
                    im.thumbnail((380, 280))
                    planche.paste(im, (x + decalage, y + 26))
            legende = f"{d['n']}   page {s['page']}" + ("" if s["pris"] == "page" else "   A CHOISIR")
            dessin.text((x + 4, y + 2), legende, fill="red", font=ImageFont.load_default(18))
        chemin = sources / f"support-{i // 8 + 1:02d}.png"
        planche.save(chemin)
        faites.append(chemin.name)
    return faites
