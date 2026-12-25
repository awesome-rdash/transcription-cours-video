"""Quels cours migrer : ceux du registre, ou ceux que la personne nomme. Les autres sont dits, jamais devinés."""

import os
from pathlib import Path

from dossier_du_cours.ancien_rangement import TRAVAIL, est_ancien, lire_ancienne_fiche
from dossier_du_cours.arborescence_du_cours import regles_avec_perimetre
from dossier_du_cours.chemins_du_cours import Chemins
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import lire_json

# Aucun cours dedans, et beaucoup de fichiers à parcourir.
A_NE_PAS_PARCOURIR = {TRAVAIL, "images", "sources", "node_modules", "venv", "__pycache__"}


def cours_du_registre(registre):
    """(dossiers présents, dossiers introuvables), chacun une fois."""
    tous = dict.fromkeys(Path(x["dossier"]) for x in registre.values() if x.get("dossier"))
    return [d for d in tous if d.is_dir()], [d for d in tous if not d.is_dir()]


def laisses_de_cote(dossiers):
    """Les anciens cours rangés près de ceux du registre, et que le registre ne connaît pas. None : pas cherché."""
    try:
        commun = Path(os.path.commonpath([d.resolve().parent for d in dossiers]))
    except ValueError:  # aucun cours, ou plusieurs disques
        return None
    if len(commun.parts) < 3:  # chercher dans tout un disque serait trop long
        return None
    connus, trouves = {d.resolve() for d in dossiers}, []
    for ici, sous_dossiers, _ in os.walk(commun):
        sous_dossiers[:] = [d for d in sous_dossiers if d not in A_NE_PAS_PARCOURIR and not d.startswith(".")]
        if est_ancien(ici) and Path(ici) not in connus:
            trouves.append(Path(ici))
    return trouves


def choisir_perimetre(donne):
    """Pour les cours qui n'en ont pas : celui de la seule règle d'« emplacements », ou celui que la personne donne."""
    connus = sorted({r["perimetre"] for r in regles_avec_perimetre()})
    if not donne and len(connus) > 1:
        erreur(f"plusieurs périmètres dans les réglages, {', '.join(connus)} : donner celui de ces cours, --perimetre.")
    return donne or next(iter(connus), None)


def lire_fiche_avant_ou_apres(ident, registre):
    """Pour comparer l'état des cours avant et après : les deux rangements se lisent."""
    dossier = registre.get(ident, {}).get("dossier")
    return (lire_json(Chemins(dossier).fiche) or lire_ancienne_fiche(dossier)) if dossier else {}
