"""fiche-technique.json : comment et quand le texte a été produit, pour un autre programme (un site, par exemple)."""

from datetime import datetime
from pathlib import Path

from cours.dossier import Cours
from phase2b.pivot.choisir_champs_publics import champs_publics
from socle.fichiers import ecrire_json, lire_json


def fiche_technique(c):
    return {"date": datetime.now().astimezone().isoformat(timespec="minutes"), **champs_publics(c)}


def ecrire_fiche(dossier):
    """À la fin de la transcription, puis à chaque assemblage."""
    ecrire_json(Path(dossier) / "fiche-technique.json", fiche_technique(Cours(dossier)))


def actualiser_fiche(dossier):
    """Une information corrigée après coup ne change ni la date ni la version qui ont produit le texte."""
    chemin = Path(dossier) / "fiche-technique.json"
    if ancienne := lire_json(chemin):
        ecrire_json(chemin, {**fiche_technique(Cours(dossier)), "date": ancienne["date"], "outil": ancienne["outil"]})
