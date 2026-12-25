"""État de l'écoute, dans travail/ecoute.json : ce que la personne a fait dans la page."""

import hashlib
import json
import re

from ecoute.blocs import texte_actuel
from ecoute.rendu import en_html
from redaction.marques import MARQUE
from socle.fichiers import ecrire_json, lire_json


def lire_etat(c):
    vide = {"blocs": {}, "ecoutees": [], "reponses": {}, "position": 0, "fini": False}
    return {**vide, **lire_json(c.travail / "ecoute.json", {})}


def numero(point):
    """Repère d'un point à trancher, stable tant que sa ligne ne change pas."""
    return hashlib.sha256(json.dumps(point, sort_keys=True).encode()).hexdigest()[:12]


def enregistrer(c, recu):
    """Une action de la page. Rend ce qu'elle doit afficher, ou lève ValueError si l'action est refusée."""
    etat, reponse = lire_etat(c), {}
    if "bloc" in recu:
        bloc, texte = str(recu["bloc"]), str(recu["texte"]).replace("\r\n", "\n").strip()
        actuel = texte_actuel(c, bloc) if re.fullmatch(r"\d+:\d+", bloc) else None
        if actuel is None:
            raise ValueError("Ce passage n'existe plus : recharge la page.")
        if MARQUE.search(texte) or re.search(r"^#{1,6} ", texte, re.M):
            raise ValueError("Un titre (#) ou une marque de diapo ne peut pas être ajouté ici.")
        avant = etat["blocs"].get(bloc, {}).get("avant", actuel)
        etat["blocs"].pop(bloc, None)
        if texte != avant:
            etat["blocs"][bloc] = {"avant": avant, "texte": texte}
        reponse = {"html": en_html(c, texte), "modifie": texte != avant}
    elif "diapo" in recu:
        diapo = int(recu["diapo"])
        if diapo not in {d["n"] for d in c.diapos}:
            raise ValueError("Diapo inconnue.")
        ecoutees = set(etat["ecoutees"]) - {diapo}
        etat["ecoutees"] = sorted(ecoutees | {diapo} if recu["ecoutee"] else ecoutees)
    elif "point" in recu:
        etat["reponses"].pop(str(recu["point"]), None)
        if texte := str(recu["reponse"]).strip():
            etat["reponses"][str(recu["point"])] = texte
    elif "position" in recu:
        etat["position"] = float(recu["position"])
    elif "fini" in recu:
        etat["fini"] = bool(recu["fini"])
    else:
        raise ValueError("Action inconnue.")
    if {"bloc", "diapo", "point"} & set(recu):
        etat["fini"] = False  # la personne reprend un cours qu'elle avait terminé
    ecrire_json(c.travail / "ecoute.json", etat)
    return reponse
