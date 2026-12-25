"""exports.json : ce que la personne veut en sortie d'un cours, et où c'est (references/formats/exports-json.md)."""

from pathlib import Path

from dossier_du_cours.arborescence_du_cours import regle_du_perimetre
from socle.console import erreur
from socle.fichiers import ecrire_json, lire_json


def lire_exports(dossier):
    if (exports := lire_json(Path(dossier) / "exports.json")) is not None:
        return exports
    # Un cours créé avant ce fichier a ses réponses dans ses informations.
    infos = lire_json(Path(dossier) / "travail" / "infos.json", {})
    anciens = {"pdf": "oui" if infos.get("pdf") is True else infos.get("pdf"), "livraisons": infos.get("livres")}
    return {k: v for k, v in anciens.items() if v}


def noter_exports(dossier, /, **champs):
    ecrire_json(Path(dossier) / "exports.json", {**lire_exports(dossier), **champs})


def reponses_a_reprendre(dossier):
    """Ce que la personne a choisi, sans où ce cours-là a été exporté ou livré."""
    return {k: v for k, v in lire_exports(dossier).items() if k not in ("dossier", "livraisons")}


def racine_des_exports(voulus, cours):
    """Celle choisie pour ce cours, sinon celle de sa règle d'« emplacements ». Jamais devinée."""
    racine = voulus.get("racine") or regle_du_perimetre(cours.get("perimetre")).get("exports")
    if not racine:
        erreur(
            "aucun dossier où exporter : demander à la personne la racine de ses cours exportés, puis la noter dans "
            'les informations du cours, {"exports": {"racine": "…"}}.'
        )
    return racine
