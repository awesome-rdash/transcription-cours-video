"""Ranger dans la sauvegarde les fichiers que l'ancien assemblage laissait à la racine du cours."""

import os
import shutil
from pathlib import Path

from dossier_du_cours.ancien_rangement import PRODUITS
from dossier_du_cours.chemins_du_cours import Chemins
from dossier_du_cours.faire_operations import Refus
from dossier_du_cours.journal_de_migration import garde, lire_journal, memes
from socle.fichiers_de_donnees import ecrire_json, provisoire_de, renommer


def changer_de_place(source, cible):
    """D'un disque à l'autre s'il le faut : la copie est entière et relue avant de retirer la première."""
    if not source.exists():
        return
    if cible.exists() and not memes(source, cible):
        raise Refus(f"existe déjà, avec un autre contenu : {cible}")
    if not cible.exists():
        provisoire = provisoire_de(cible)
        shutil.copy2(source, provisoire)
        with open(provisoire, "rb+") as f:
            os.fsync(f.fileno())
        if not memes(source, provisoire):
            raise OSError(f"copie différente de l'original : {provisoire}")
        renommer(provisoire, cible)
    source.unlink()


def nettoyer(dossier):
    """Rend ce qu'il faut en dire."""
    c, journal = Chemins(Path(dossier).resolve()), lire_journal(dossier)
    if not journal or not c.fiche.exists():
        return ["laissé : pas migré, ou pas jusqu'au bout"]
    if not c.pivot.exists():
        return ["laissé : pas encore assemblé, ses anciens fichiers sont les seuls à montrer le texte"]
    # Seulement ceux d'avant la migration : un document.html ou un PDF fait depuis n'est pas ancien.
    noms = [nom for nom in PRODUITS if nom in journal["inventaire"]]
    # Noté avant de bouger quoi que ce soit : « annuler » saura où les reprendre.
    ecrire_json(c.journal_de_migration, {**journal, "anciens_produits": noms})
    journal["anciens_produits"] = noms
    ranges = [nom for nom in noms if (c.dossier / nom).exists()]
    for nom in ranges:
        changer_de_place(c.dossier / nom, garde(journal, nom))
    return [f"rangé dans la sauvegarde : {nom}" for nom in ranges] or ["rien à ranger"]


def remettre_anciens_produits(dossier, journal):
    for nom in journal.get("anciens_produits", []):
        changer_de_place(garde(journal, nom), Path(dossier) / nom)
