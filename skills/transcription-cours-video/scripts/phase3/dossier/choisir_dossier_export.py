"""Le dossier d'export d'un cours, sous la racine des exports : le même d'une fois à l'autre."""

import re
from itertools import count
from pathlib import Path

from phase3.dossier.lire_donnees_exportees import donnees_du_cours
from phase3.dossier.nommer_fichiers_export import dossiers_du_cours
from socle.console_du_script import erreur


def choisir_dossier(racine, pivot, note=None):
    """`note` : le dossier de la dernière fois, renommé si la place du cours a changé."""
    voulu = Path(racine).expanduser().resolve().joinpath(*dossiers_du_cours(pivot["cours"]))
    ancien = Path(note) if note else None
    if ancien and ancien.is_dir():
        if ancien.parent == voulu.parent and re.fullmatch(re.escape(voulu.name) + r"( \(\d+\))?", ancien.name):
            return ancien
        nouveau = premier_libre(voulu, pivot["id"])
        try:
            nouveau.parent.mkdir(parents=True, exist_ok=True)
            return ancien.rename(nouveau)
        except OSError as e:
            erreur(f"le dossier d'export change de nom, et {ancien} n'a pas pu devenir {nouveau} : {e}")
    return premier_libre(voulu, pivot["id"])


def premier_libre(voulu, ident):
    """Un dossier déjà là est à un autre cours, sauf s'il contient les données de celui-ci."""
    for n in count(1):
        dossier = voulu if n == 1 else voulu.with_name(f"{voulu.name} ({n})")
        if not dossier.exists() or donnees_du_cours(dossier, ident):
            return dossier
