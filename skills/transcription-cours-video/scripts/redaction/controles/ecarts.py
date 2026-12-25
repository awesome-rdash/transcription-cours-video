"""Contrôle des écarts avec une source : encadrés Écart."""

from cours.corrections import ecarts_de_source, sources_a_comparer
from socle.temps import hms
from texte_de_travail.marques_du_texte import ENCADRE_ECART


def controler_ecarts(texte, corrections):
    """Chaque point tranché dont la source change un fait a son encadré, et l'inverse."""
    encadres, attendus = len(ENCADRE_ECART.findall(texte)), len(ecarts_de_source(corrections))
    if encadres == attendus:
        return []
    return [f"{encadres} encadré(s) **Écart** pour {attendus} point(s) tranché(s) avec source et « ecart_source »"]


def controler_comparaisons(corrections):
    """Points tranchés avec une source, sans `ecart_source` : un cours fait avant ce champ, ou un oubli."""
    moments = [hms(x["t"]) for x in sources_a_comparer(corrections)]
    return [f"source citée sans « ecart_source », change-t-elle un fait ? {moments}"] if moments else []
