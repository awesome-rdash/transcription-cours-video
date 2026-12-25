"""Donner leur titre aux diapos et retirer les images qui n'en sont pas."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from socle.fichiers_de_donnees import ecrire_json, lire_json
from sources_du_cours.nom_image_diapo import nom_image
from sources_du_cours.planches_de_controle import planches


def titrer(dossier, titres):
    """Donne les titres, retire les diapos dont le titre est null, et renumérote."""
    chemins = chemins_du_cours(dossier)
    dossier, diapos = chemins.dossier, lire_json(chemins.diapos)
    gardees = []
    for d in diapos:
        cle = str(d["n"])
        if cle in titres and titres[cle] is None and (gardees or len(diapos) > 1):
            if d["image"]:
                (dossier / d["image"]).unlink(missing_ok=True)
            continue
        d["titre"] = titres.get(cle) or d.get("titre")
        gardees.append(d)
    if gardees:
        gardees[0]["debut"] = min(gardees[0]["debut"], diapos[0]["debut"])
    for n, d in enumerate(gardees, 1):
        d["n"] = n
        if d["image"]:
            nouveau = "images/" + nom_image(d)
            (dossier / d["image"]).replace(dossier / nouveau)
            d["image"] = nouveau
    ecrire_json(chemins.diapos, gardees)
    if len(gardees) < len(diapos):
        planches(dossier, gardees)  # celles d'avant montrent les anciens numéros
    return gardees
