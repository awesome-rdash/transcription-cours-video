"""Les images du document : largeur choisie d'après la taille de leur texte, poids réduit."""

import base64
import io
import mimetypes

A_COTE = 100  # mm ; au-delà, le texte à droite serait trop serré
HAUTEUR_A_COTE = 75
AGRANDIES = (135, 178)  # mm ; la dernière est toute la largeur de la page
HAUTEUR_MAX = 150

LARGEUR_LUE = 1600  # pixels ; toutes les images sont mesurées à cette largeur
COLONNE = 100
TROP_PETIT = 4.2  # points ; hauteur d'une ligne, du haut des lettres hautes au bas des lettres basses
LIGNES_TOLEREES = 25  # morceaux de ligne, un par colonne : un logo ou un pied de page n'agrandit pas l'image


def hauteurs_du_texte(image):
    """Hauteur de chaque morceau de ligne de texte, en part de la largeur de l'image.

    Dans une colonne étroite, une ligne de texte est une bande de rangées riches en contrastes entre deux rangées vides.
    """
    import numpy as np

    lue = image.convert("L").resize((LARGEUR_LUE, max(1, round(image.height * LARGEUR_LUE / image.width))))
    contrastes = np.abs(np.diff(np.asarray(lue).astype(np.int16), axis=1)) > 50
    hauteurs = []
    for x in range(0, LARGEUR_LUE - COLONNE + 1, COLONNE):
        par_rangee = contrastes[:, x : x + COLONNE].sum(1)
        bords = np.flatnonzero(np.diff(np.r_[0, (par_rangee >= 2).astype(np.int8), 0]))
        for debut, fin in zip(bords[::2], bords[1::2]):
            if 6 <= fin - debut <= 80 and np.percentile(par_rangee[debut:fin], 60) >= 5:
                hauteurs.append((fin - debut) / LARGEUR_LUE)
    return hauteurs


def largeur(image):
    """(largeur en mm, agrandie) : la plus petite largeur où le texte se lit."""
    forme = image.width / image.height
    a_cote = min(A_COTE, HAUTEUR_A_COTE * forme)
    hauteurs = hauteurs_du_texte(image)

    def lisible(mm):
        return sum(h * mm * 72 / 25.4 < TROP_PETIT for h in hauteurs) < LIGNES_TOLEREES

    if lisible(a_cote):
        return a_cote, False
    voulue = next((mm for mm in AGRANDIES if lisible(mm)), AGRANDIES[-1])
    voulue = min(voulue, HAUTEUR_MAX * forme)
    return voulue, voulue > a_cote


def balise(chemin):
    """Attributs de <img>. Le fichier d'origine ne change pas : le texte rédigé s'en sert."""
    from PIL import Image

    try:
        with Image.open(chemin) as ouverte:
            image = ouverte.convert("RGBA")
    except OSError:  # format inconnu de Pillow : le navigateur saura peut-être le lire
        return f'src="{integrer(chemin)}"'
    opaque = Image.new("RGB", image.size, "white")
    opaque.paste(image, mask=image.getchannel("A"))
    mm, agrandie = largeur(opaque)
    cote = 1600 if agrandie else 1280
    opaque.thumbnail((cote, cote), Image.LANCZOS)
    tampon = io.BytesIO()
    opaque.save(tampon, "JPEG", quality=75, subsampling=0, optimize=True, progressive=True)
    donnees = base64.b64encode(tampon.getvalue()).decode()
    classe = "agrandie" if agrandie else "a-cote"
    return f'class="{classe}" style="width:{mm:.0f}mm" src="data:image/jpeg;base64,{donnees}"'


def integrer(chemin):
    """Image dans le HTML : le fichier reste lisible où qu'on le déplace."""
    genre = mimetypes.guess_type(chemin.name)[0] or "image/png"
    return f"data:{genre};base64," + base64.b64encode(chemin.read_bytes()).decode()
