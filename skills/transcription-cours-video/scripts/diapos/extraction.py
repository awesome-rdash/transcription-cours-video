"""Tirer de la vidéo une image par diapo, et l'enregistrer."""

from pathlib import Path

from diapos.bandes import sans_bandes
from diapos.calage import dernier_visible, vers_cours
from diapos.detection import detecter
from diapos.doublons import dedoublonner, meme_diapo, meme_texte, titres_differents
from diapos.planches import planches
from diapos.video import lire_images, parcourir, vignette
from socle.console import erreur
from socle.fichiers import ecrire_json
from socle.noms import slug
from socle.temps import hms


def nom_image(d):
    return f"{d['n']:03d}_{hms(d['debut'], '-')}_{slug(d.get('titre')) or 'sans-titre'}.png"


def enregistrer(dossier, diapos, images):
    from PIL import Image

    dossier = Path(dossier)
    for ancienne in (dossier / "images").glob("*.png"):
        ancienne.unlink()
    for n, (image, d) in enumerate(zip(images, diapos), 1):  # images d'abord : va au bout et ferme la vidéo
        d["n"], d["debut"] = n, round(d["debut"], 1)
        d["image"] = None
        if image is not None:
            d["image"] = "images/" + nom_image(d)
            pil = sans_bandes(image.to_image())
            pil.thumbnail((1280, 1280), Image.LANCZOS)
            pil.save(dossier / d["image"], optimize=True)
    ecrire_json(dossier / "travail" / "diapos.json", diapos)
    return planches(dossier, diapos)


def depuis_images(sources, seuil):
    """Cherche les changements d'image. Rend (nombre de changements, diapos, leurs images)."""
    if not sources:
        erreur("indiquer la vidéo.")
    vues = []
    for v in sources:
        for vue, instant in zip(*parcourir(v["fichier"])):
            t = vers_cours(instant, v["segments"])
            if t is not None:
                vues.append((t, vue))
    if not vues:
        erreur("aucune image lisible dans cette vidéo.")
    temps, vignettes = map(list, zip(*sorted(vues, key=lambda x: x[0])))
    plages, fixe = detecter(vignettes, temps, seuil)

    def pareil(x, y):
        return meme_diapo(vignettes[x["i"]], vignettes[y["i"]], fixe)

    brutes = [{"debut": t, "titre": None, "texte": None, "i": i} for t, i in plages]
    diapos = dedoublonner(brutes, pareil)
    return len(brutes), diapos, lire_images(sources, [temps[d.pop("i")] for d in diapos])


def depuis_horodatages(sources, changements, duree):
    """Part des horodatages de la plateforme. Rend (nombre de changements, diapos, leurs images)."""
    if not changements:
        erreur("la plateforme ne donne pas d'horodatages : utiliser « detecter ».")
    brutes = [{"debut": float(x["t"]), "titre": x.get("titre"), "texte": x.get("texte")} for x in changements]
    brutes.sort(key=lambda d: d["debut"])
    # Juste avant le changement suivant : toutes les animations sont passées.
    fins = [max(d["debut"], suivante["debut"] - 0.7) for d, suivante in zip(brutes, brutes[1:])]
    fins.append(max(brutes[-1]["debut"] + 2, duree - 1))
    fins = [dernier_visible(d["debut"], t, sources) for d, t in zip(brutes, fins)]
    for image, d, t in zip(lire_images(sources, fins), brutes, fins):
        d["t_image"], d["vignette"] = t, None if image is None else vignette(image)

    def pareil(x, y):
        if x["vignette"] is None or y["vignette"] is None:
            return meme_texte(x, y)
        return not titres_differents(x, y) and meme_diapo(x["vignette"], y["vignette"])

    diapos = dedoublonner(brutes, pareil)
    for d in diapos:
        del d["vignette"]
    return len(brutes), diapos, lire_images(sources, [d.pop("t_image") for d in diapos])
