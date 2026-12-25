"""Contrôle des marques ⚠ des doutes."""

import re

from socle.horodatages_affiches import hms
from texte_de_travail.marques_du_texte import DOUTE


def controler_doutes(texte, corrections):
    """Chaque doute ouvert a sa marque ⚠, et l'inverse."""
    problemes = []
    if mal := [m for m in re.findall(r"\[⚠[^\]]*\]", texte) if not DOUTE.fullmatch(m)]:
        problemes.append(f"marques mal écrites {mal}")
    ouverts = {hms(x["t"]) for x in corrections if x["type"] == "doute" and not x.get("decision")}
    if seuls := set(DOUTE.findall(texte)) ^ ouverts:
        problemes.append(f"marques ⚠ sans doute ouvert, ou doutes ouverts sans marque : {sorted(seuls)}")
    return problemes
