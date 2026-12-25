"""Faire passer un cours de l'ancien rangement au nouveau, ou finir une migration coupée."""

from pathlib import Path

from dossier_du_cours.ancien_rangement import est_ancien
from dossier_du_cours.chemins_du_cours import Chemins
from dossier_du_cours.faire_operations import Refus, faire
from dossier_du_cours.journal_de_migration import inventaire, lire_journal
from dossier_du_cours.preparer_migration import preparer
from dossier_du_cours.sauvegarder_petits_fichiers import sauvegarder
from socle.fichiers_de_donnees import ecrire_json


def etat_de_migration(dossier):
    """« migré », « coupé », « ancien » ou « introuvable »."""
    c = Chemins(dossier)
    if c.fiche.exists():
        return "migré"
    if c.journal_de_migration.exists():
        return "coupé"
    return "ancien" if est_ancien(dossier) else "introuvable"


def migrer(dossier, perimetre, sauvegarde):
    """`sauvegarde` : rend le dossier de sauvegarde du jour, ouvert au premier cours. Rend ce qu'il faut en dire."""
    c, etat = Chemins(Path(dossier).resolve()), etat_de_migration(dossier)
    if etat == "introuvable":
        raise Refus("ce dossier n'est pas un cours")
    if etat == "migré":
        return ["déjà migré"]
    journal, dire = lire_journal(c.dossier), ["migration coupée, finie"]
    if not journal:
        prevu = preparer(c.dossier, perimetre)
        if prevu["conflits"]:
            raise Refus(" ; ".join(prevu["conflits"]))
        avant, dire = inventaire(c.dossier), prevu["dire"]
        ici = sauvegarder(c.dossier, avant, sauvegarde())
        journal = {"sauvegarde": str(ici.resolve()), "operations": prevu["operations"], "inventaire": avant}
        ecrire_json(ici / c.journal_de_migration.name, journal)
        ecrire_json(c.journal_de_migration, journal)
    return dire + [x for op in journal["operations"] if (x := faire(c.dossier, journal, op))]
