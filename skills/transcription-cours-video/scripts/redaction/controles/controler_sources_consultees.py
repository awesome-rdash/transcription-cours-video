"""Contrôle de la liste des sources consultées : le PDF la montre telle quelle."""

import re

ORIGINES = ("document du cours", "réglages", "liste du sujet", "approuvée par la personne")
CHEMIN = re.compile(r"\b[A-Za-z]:[\\/]|^[\\/~]|^file:")


def controler_sources_consultees(sources):
    if not isinstance(sources, list) or not all(isinstance(s, dict) for s in sources):
        return ["une liste d'objets est attendue"]
    problemes = []
    for n, s in enumerate(sources, 1):
        titre, cherches, trouves = str(s.get("titre") or ""), s.get("points_cherches"), s.get("points_trouves")
        if not titre or CHEMIN.search(titre):
            problemes.append(f"source {n} : « titre » absent, ou chemin de la machine à la place d'un titre")
        if s.get("origine") not in ORIGINES:
            problemes.append(f"source {n} : « origine » à choisir entre {', '.join(ORIGINES)}")
        if not (type(cherches) is type(trouves) is int and 0 <= trouves <= cherches and cherches):
            problemes.append(f"source {n} : « points_trouves » entre 0 et « points_cherches », lui-même au moins 1")
    return problemes
