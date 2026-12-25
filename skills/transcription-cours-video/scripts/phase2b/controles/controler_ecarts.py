"""Contrôle des encadrés Écart : leur dernière ligne dit s'ils portent une décision ou un doute maintenu."""

import re

from mise_en_forme.mention_sans_decision import SANS_DECISION
from socle.horodatages_affiches import hms
from texte_de_travail.corrections_jsonl import ecarts_de_source, maintenus, sources_a_comparer
from texte_de_travail.marques_du_texte import ENCADRE_ECART

ANCIEN_ENCADRE = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Doute\*\*", re.M)


def controler_ecarts(texte, corrections):
    """Un encadré par doute maintenu, un par point tranché dont la source change un fait, et aucun autre."""
    problemes = []
    if anciens := len(ANCIEN_ENCADRE.findall(texte)):
        problemes.append(f"{anciens} encadré(s) **Doute** : écrire un encadré **Écart**, fini par « Doute maintenu : »")
    fins = [e.strip().splitlines()[-1].strip("* ") for e in ENCADRE_ECART.findall(texte)]
    if ouverts := sum(SANS_DECISION.rstrip(".") in fin for fin in fins):
        problemes.append(f"{ouverts} encadré(s) **Écart** sans décision : l'export les écrit seul, les retirer du lot")
    doutes = sum(fin.lower().startswith("doute maintenu") for fin in fins)
    if doutes != (attendus := len(maintenus(corrections))):
        problemes.append(
            f"{doutes} encadré(s) **Écart** fini(s) par « Doute maintenu : » pour {attendus} décision(s) "
            "« doute maintenu »"
        )
    tranches = len(fins) - ouverts - doutes
    if tranches != (attendus := len(ecarts_de_source(corrections))):
        problemes.append(
            f"{tranches} encadré(s) **Écart** fini(s) par ce qui est retenu pour {attendus} point(s) tranché(s) "
            "avec source et « ecart_source »"
        )
    return problemes


def controler_titres_des_sources(texte, corrections):
    """Un même organisme publie beaucoup de documents la même année : son nom ne dit pas lequel."""
    encadres = " ".join(" ".join(ENCADRE_ECART.findall(texte)).replace("**", "").split())
    points = ecarts_de_source(corrections) + maintenus(corrections)
    titres = dict.fromkeys(" ".join((s.get("titre") or "").split()) for x in points for s in x.get("sources") or [])
    absents = [t for t in titres if t not in encadres]
    return [f"titre complet de la source absent des encadrés **Écart** : {absents}"] if absents else []


def controler_comparaisons(corrections):
    """Points tranchés avec une source, sans `ecart_source` : un cours fait avant ce champ, ou un oubli."""
    moments = [hms(x["t"]) for x in sources_a_comparer(corrections)]
    return [f"source citée sans « ecart_source », change-t-elle un fait ? {moments}"] if moments else []
