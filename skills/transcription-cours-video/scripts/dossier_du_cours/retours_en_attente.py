"""Ce que la personne a écrit dans la page d'écoute, et que rien n'a encore reporté dans le cours."""

from dossier_du_cours.chemins_du_cours import Chemins
from socle.fichiers_de_donnees import lire_json


def ecoute_en_attente(dossier):
    """Sans refuser un ancien rangement : ce fichier n'a pas changé de place, et la migration le demande aussi."""
    etat = lire_json(Chemins(dossier).ecoute, {})
    return bool(etat.get("blocs") or etat.get("reponses") or etat.get("notes"))
