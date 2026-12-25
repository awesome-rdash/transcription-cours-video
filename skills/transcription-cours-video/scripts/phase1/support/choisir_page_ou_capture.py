"""Montrer la page du support ou la capture de la vidéo."""

import shutil

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from socle.fichiers_de_donnees import ecrire_json, lire_json
from sources_du_cours.planches_de_controle import planches


def poser(dossier, d, choix):
    """Met la page ou la capture dans images/. Le texte de la page ne vaut que si c'est elle qu'on montre."""
    s = d.get("support")
    if not s or s["pris"] == choix:
        return False
    shutil.copyfile(dossier / s["image" if choix == "page" else "capture"], dossier / d["image"])
    s["pris"] = choix
    if "texte" in s:
        d["texte"] = s["texte"] if choix == "page" else None
    return True


def choisir(dossier, numeros, choix):
    """Montre la page ou la capture pour ces diapos. Rend celles qui ont changé."""
    chemins = chemins_du_cours(dossier)
    diapos = lire_json(chemins.diapos)
    changees = [d["n"] for d in diapos if d["n"] in numeros and poser(chemins.dossier, d, choix)]
    ecrire_json(chemins.diapos, diapos)
    planches(dossier, diapos)
    return changees
