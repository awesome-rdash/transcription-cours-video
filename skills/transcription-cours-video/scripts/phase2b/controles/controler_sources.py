"""Contrôle des sources citées : un titre, et un apport court, reformulé."""

from socle.horodatages_affiches import hms

APPORT_MAX = 400


def controler_sources(corrections):
    """Sans titre, une source ne se cite pas ; un long apport est un passage recopié, donc l'œuvre d'autrui."""
    problemes = []
    for x in corrections:
        for s in x.get("sources") or []:
            if not s.get("titre"):
                problemes.append(f"source sans « titre » au point {hms(x['t'])}")
            if (longueur := len(s.get("apport") or "")) > APPORT_MAX:
                problemes.append(
                    f"« apport » de {longueur} caractères au point {hms(x['t'])} : {APPORT_MAX} au plus, à reformuler"
                )
    return problemes
