"""Ce que la personne a écrit dans la page d'écoute, et que rien n'a encore reporté dans le cours."""

from pathlib import Path

from socle.fichiers import lire_json


def ecoute_en_attente(travail):
    etat = lire_json(Path(travail) / "ecoute.json", {})
    return bool(etat.get("blocs") or etat.get("reponses") or etat.get("notes"))
