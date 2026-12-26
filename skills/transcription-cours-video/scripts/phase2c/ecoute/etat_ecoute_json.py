"""État de l'écoute, dans travail/ecoute.json : ce que la personne a fait dans la page."""

import hashlib
import json
import re

from phase2c.ecoute.bloc_en_html import en_html
from phase2c.ecoute.deplacer_paragraphe import coller, detacher, lies, suivre
from socle.fichiers_de_donnees import ecrire_json, lire_json
from texte_de_travail.blocs_modifiables import texte_actuel
from texte_de_travail.decouper_en_paragraphes import paragraphes
from texte_de_travail.marques_du_texte import MARQUE


def lire_etat(c):
    vide = {"blocs": {}, "deplacements": [], "notes": {}, "ecoutees": [], "reponses": {}, "position": 0, "fini": False}
    return {**vide, **lire_json(c.chemins.ecoute, {})}


def numero(point):
    """Repère d'un point à trancher, stable tant que sa ligne ne change pas."""
    return hashlib.sha256(json.dumps(point, sort_keys=True).encode()).hexdigest()[:12]


def vue(c, etat, bloc, avant):
    """Un bloc tel que la page l'affiche."""
    texte = etat["blocs"].get(bloc, {}).get("texte", avant)
    parties = [{"separateur": s, "texte": p, "html": en_html(c, p)} for s, p in paragraphes(texte)]
    return {"id": bloc, "avant": avant, "texte": texte, "paragraphes": parties, "lies": lies(etat, bloc)}


def vues(c, etat, blocs):
    return {"blocs": [vue(c, etat, b, texte_actuel(c, b)) for b in blocs]}


def lire_bloc(c, bloc):
    """Le texte du bloc dans le fichier. Un repère mal écrit ou périmé est refusé."""
    actuel = texte_actuel(c, bloc) if re.fullmatch(r"\d+:\d+", bloc) else None
    if actuel is None:
        raise ValueError("Ce passage n'existe plus : recharge la page.")
    return actuel


def noter_bloc(c, etat, bloc, texte):
    texte, actuel = texte.strip(), lire_bloc(c, bloc)
    if MARQUE.search(texte) or re.search(r"^#{1,6} ", texte, re.M):
        raise ValueError("Un titre (#) ou une marque de diapo ne peut pas être ajouté ici.")
    avant = etat["blocs"].get(bloc, {}).get("avant", actuel)
    etat["blocs"].pop(bloc, None)
    if texte != avant:
        etat["blocs"][bloc] = {"avant": avant, "texte": texte}


def deplacer(c, etat, de, vers, attendu):
    """Vers une diapo plus haut, le premier paragraphe du bloc ; vers une diapo plus bas, le dernier."""
    source, cible = (etat["blocs"].get(b, {}).get("texte", lire_bloc(c, b)) for b in (de, vers))
    if de == vers:
        raise ValueError("Aucun paragraphe à déplacer.")
    monte = [int(x) for x in vers.split(":")] < [int(x) for x in de.split(":")]
    restant, passage = detacher(source, premier=monte)
    if passage != attendu:
        raise ValueError("Ce texte a changé : recharge la page.")
    noter_bloc(c, etat, de, restant)
    noter_bloc(c, etat, vers, coller(cible, passage) if monte else coller(passage, cible))
    etat["deplacements"] = suivre(etat["deplacements"], de, vers, passage)


def annuler(c, etat, bloc):
    """Rend leur texte d'avant au bloc et à ceux qu'un déplacement lui lie : sinon le passage serait perdu ou doublé."""
    blocs = [bloc, *lies(etat, bloc)]
    for b in blocs:
        noter_bloc(c, etat, b, lire_bloc(c, b))
    etat["deplacements"] = [d for d in etat["deplacements"] if not {d["de"], d["vers"]} & set(blocs)]
    return blocs


def lire_diapo(c, n):
    if int(n) not in {d["n"] for d in c.diapos}:
        raise ValueError("Diapo inconnue.")
    return int(n)


def remplir(champs, nom, texte):
    """Un champ vidé disparaît."""
    champs.pop(nom, None)
    if texte := texte.strip():
        champs[nom] = texte


def enregistrer(c, recu):
    """Une action de la page. Rend ce qu'elle doit afficher, ou lève ValueError si l'action est refusée."""
    etat, reponse = lire_etat(c), {}
    if "bloc" in recu:
        bloc = str(recu["bloc"])
        noter_bloc(c, etat, bloc, str(recu["texte"]).replace("\r\n", "\n"))
        reponse = vues(c, etat, [bloc])
    elif "deplacer" in recu:
        de, vers = str(recu["deplacer"]), str(recu["vers"])
        deplacer(c, etat, de, vers, str(recu["passage"]))
        reponse = vues(c, etat, sorted({de, vers, *lies(etat, de), *lies(etat, vers)}))
    elif "annuler" in recu:
        reponse = vues(c, etat, annuler(c, etat, str(recu["annuler"])))
    elif "diapo" in recu:
        diapo = lire_diapo(c, recu["diapo"])
        ecoutees = set(etat["ecoutees"]) - {diapo}
        etat["ecoutees"] = sorted(ecoutees | {diapo} if recu["ecoutee"] else ecoutees)
    elif "note" in recu:
        remplir(etat["notes"], str(lire_diapo(c, recu["note"])), str(recu["texte"]).replace("\r\n", "\n"))
    elif "point" in recu:
        remplir(etat["reponses"], str(recu["point"]), str(recu["reponse"]))
    elif "position" in recu:
        etat["position"] = float(recu["position"])
    elif "fini" in recu:
        etat["fini"] = bool(recu["fini"])
    else:
        raise ValueError("Action inconnue.")
    if {"bloc", "deplacer", "annuler", "note", "diapo", "point"} & set(recu):
        etat["fini"] = False  # la personne reprend un cours qu'elle avait terminé
    ecrire_json(c.chemins.ecoute, etat)
    return reponse
