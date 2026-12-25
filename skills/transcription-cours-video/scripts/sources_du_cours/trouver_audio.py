"""Le fichier audio d'un cours."""

from pathlib import Path

from socle.console import erreur


def audio_du_cours(dossier):
    if fichier := next(iter(sorted((Path(dossier) / "travail").glob("audio.*"))), None):
        return fichier
    erreur("pas d'audio dans travail/ : récupérer l'audio du cours, puis relancer.")
