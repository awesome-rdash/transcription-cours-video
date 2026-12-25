"""Modèle, langue et mots d'une transcription : une reprise garde ceux du premier lancement."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from phase2a.transcription.modele_whisper import modele_du_cours
from socle.fichiers_de_donnees import lire_json


def choix_du_premier_lancement(dossier, modele, langue, mots):
    """L'état de la transcription, complété par ce qui est demandé maintenant. N'écrit rien."""
    etat = lire_json(chemins_du_cours(dossier).transcription, {})
    etat["modele"] = etat.get("modele") or modele or modele_du_cours(dossier)
    etat["langue"] = etat.get("langue") or langue
    etat["mots_donnes"] = mots or etat.get("mots_donnes")
    return etat
