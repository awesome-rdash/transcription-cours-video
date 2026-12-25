"""Le dossier d'export d'un cours, sous la racine des exports : le même d'une fois à l'autre."""

import re
from itertools import chain, count
from pathlib import Path

from phase3.dossier.lire_donnees_exportees import donnees_du_cours, donnees_presentes
from phase3.dossier.nommer_fichiers_export import dossier_abrege, dossiers_du_cours
from socle.console_du_script import erreur


def choisir_dossier(racine, pivot, note=None):
    """`note` : le dossier de la dernière fois, renommé si la place du cours a changé."""
    parent = Path(racine).expanduser().resolve().joinpath(*dossiers_du_cours(pivot["cours"])[:-1])
    ancien = Path(note) if note else None
    if ancien and ancien.is_dir():
        # « (2) » ou « (2025) » : il reste, même si l'autre cours n'est plus là.
        suffixes = ["", *re.findall(r" \(\d+\)$", ancien.name)]
        if any(ancien == dossier_abrege(pivot["cours"], parent, s) for s in suffixes):
            return ancien
        nouveau = premier_libre(parent, pivot)
        try:
            nouveau.parent.mkdir(parents=True, exist_ok=True)
            return ancien.rename(nouveau)
        except OSError as e:
            erreur(f"le dossier d'export change de nom, et {ancien} n'a pas pu devenir {nouveau} : {e}")
    return premier_libre(parent, pivot)


def premier_libre(parent, pivot):
    """Un dossier déjà là est à un autre cours, sauf s'il contient les données de celui-ci."""
    voulu = dossier_abrege(pivot["cours"], parent)
    annee = annee_a_ajouter(voulu, pivot["cours"])
    for suffixe in chain([""], [f" ({annee})"] if annee else [], (f" ({n})" for n in count(2))):
        dossier = dossier_abrege(pivot["cours"], parent, suffixe)
        if not dossier.exists() or donnees_du_cours(dossier, pivot["id"]):
            return dossier


def annee_a_ajouter(voulu, cours):
    """L'année de la vidéo, si `voulu` contient le même cours enregistré une autre année. Sinon None."""

    def annee(c):
        """Un cours recomposé vient de plusieurs vidéos : ce n'est pas un autre enregistrement."""
        return None if c.get("extraits") else (c.get("date_video") or "")[:4]

    for autre in (d["cours"] for d in donnees_presentes(voulu).values()):
        if autre["titre"] == cours["titre"] and annee(autre) and annee(cours) and annee(autre) != annee(cours):
            return annee(cours)
    return None
