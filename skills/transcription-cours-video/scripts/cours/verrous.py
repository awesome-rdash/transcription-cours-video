"""Refus avant le PDF et la livraison : ce qui ne doit pas manquer dans la version finale."""

from pathlib import Path

from socle.console import erreur
from socle.fichiers import lire_json


def refuser_ecoute_en_attente(travail):
    """Ce que la personne a écrit dans la page d'écoute ne doit pas manquer dans la version finale."""
    etat = lire_json(Path(travail) / "ecoute.json", {})
    if etat.get("blocs") or etat.get("reponses") or etat.get("notes"):
        erreur("des corrections de la page d'écoute ne sont pas reportées : « 6-ecouter-et-corriger.py reprendre ».")


def refuser_sans_relecture(infos):
    """La relecture complète est toujours due ; si elle n'a pas pu se faire, le document doit le dire."""
    if not infos.get("relecture_modele"):
        erreur(
            "relecture complète par Opus pas notée (étape 5a). Une fois faite, remplir « relecture_modele » avec "
            "« 0-suivre-cours.py completer ». Opus indisponible : y écrire « aucune »."
        )
