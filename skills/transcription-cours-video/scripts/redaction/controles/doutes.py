"""Contrôle des doutes : marques ⚠ et encadrés Doute."""

import re

from cours.corrections import maintenus
from redaction.marques import DOUTE
from socle.temps import hms

ENCADRE_DOUTE = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Doute\*\*", re.M)


def controler_doutes(texte, corrections):
    """Chaque doute ouvert a sa marque ⚠, chaque doute maintenu son encadré, et l'inverse."""
    problemes = []
    if mal := [m for m in re.findall(r"\[⚠[^\]]*\]", texte) if not DOUTE.fullmatch(m)]:
        problemes.append(f"marques mal écrites {mal}")
    ouverts = {hms(x["t"]) for x in corrections if x["type"] == "doute" and not x.get("decision")}
    if seuls := set(DOUTE.findall(texte)) ^ ouverts:
        problemes.append(f"marques ⚠ sans doute ouvert, ou doutes ouverts sans marque : {sorted(seuls)}")
    encadres, gardes = len(ENCADRE_DOUTE.findall(texte)), len(maintenus(corrections))
    if encadres != gardes:
        problemes.append(f"{encadres} encadré(s) **Doute** pour {gardes} décision(s) « doute maintenu »")
    return problemes
