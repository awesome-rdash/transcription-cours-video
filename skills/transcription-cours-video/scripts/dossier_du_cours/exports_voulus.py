"""exports.json : ce que la personne veut en sortie d'un cours, et où c'est (references/formats/exports-json.md)."""

from dossier_du_cours.arborescence_du_cours import regle_du_perimetre
from dossier_du_cours.chemins_du_cours import chemins_du_cours
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire_json, lire_json


def lire_exports(dossier):
    return lire_json(chemins_du_cours(dossier).exports, {})


def noter_exports(dossier, /, **champs):
    ecrire_json(chemins_du_cours(dossier).exports, {**lire_exports(dossier), **champs})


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
