"""Le fichier audio d'un cours."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from socle.console_du_script import erreur


def audio_du_cours(dossier):
    if audios := chemins_du_cours(dossier).audios():
        return audios[0]
    erreur("pas d'audio dans sources/ : récupérer l'audio du cours, puis relancer.")
