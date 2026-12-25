"""Lire pivot.json, le contrat entre la rédaction et les exports (references/formats/pivot-json.md)."""

from socle.console import erreur
from socle.fichiers import lire_json

FORMAT = 1  # change quand une clé est renommée, retirée, ou change de sens ; pas quand une clé s'ajoute


def lire_pivot(chemin):
    pivot = lire_json(chemin, {})
    if pivot.get("format") != FORMAT:
        erreur(f"{chemin} manque, ou n'est pas au format {FORMAT} : relancer l'assemblage du cours.")
    return pivot
