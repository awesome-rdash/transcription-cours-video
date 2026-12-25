"""Fait le PDF d'un cours à partir de pivot.json, et le range dans son dossier d'export avec les autres fichiers.

    7-creer-pdf.py <cours> [--proteger]

Refuse tant qu'un doute ou un écart n'a pas été tranché (6-trancher-doutes.py lister), ou que ce que la personne a
écrit dans la page n'est pas reporté (6-ecouter-et-corriger.py reprendre). Sans pivot.json, lancer d'abord
5-controler-et-assembler.py assembler.
Imprime avec Chrome, Edge ou Chromium, sans fenêtre. Sans navigateur, laisse document.html dans le dossier du cours.
--proteger : l'utilisateur tape un mot de passe dans une fenêtre. Il n'est ni affiché ni enregistré.
"""

import argparse
import tempfile
from pathlib import Path

from dossier_du_cours.exports_voulus import lire_exports, noter_exports, racine_des_exports
from pdf.document import composer
from pdf.impression import produire
from pdf.protection import demander_mot_de_passe
from phase3.dossier.choisir_dossier_export import choisir_dossier
from phase3.dossier.ecrire_dossier_export import ecrire_dossier
from phase3.dossier.nommer_fichiers_export import prefixe_du_dossier
from pivot_du_cours.lire_pivot import lire_pivot
from pivot_du_cours.refuser_document_incomplet import refuser_points_ouverts, refuser_retours_en_attente
from socle.console import erreur
from socle.fichiers import ecrire


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("dossier")
    analyseur.add_argument("--proteger", action="store_true")
    args = analyseur.parse_args()

    dossier = Path(args.dossier).resolve()
    pivot, voulus = lire_pivot(dossier / "pivot.json"), lire_exports(dossier)
    refuser_retours_en_attente(pivot)
    refuser_points_ouverts(pivot)
    # Avant l'impression : un dossier impossible se dit tout de suite.
    export = choisir_dossier(racine_des_exports(voulus, pivot["cours"]), pivot, voulus.get("dossier"))
    noter_exports(dossier, dossier=str(export))
    export.mkdir(parents=True, exist_ok=True)
    prefixe = prefixe_du_dossier(pivot["cours"], export)
    contenu = composer(pivot, dossier)
    proteger = args.proteger or voulus.get("pdf") == "protégé"
    mot_de_passe = demander_mot_de_passe() if proteger else None
    if proteger and not mot_de_passe:
        erreur("pas de mot de passe donné : aucun PDF créé.")

    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "document.pdf"
        if produire(contenu, pdf, mot_de_passe):
            taille = pdf.stat().st_size / 1e6
            ecrire_dossier(dossier, pivot, export, prefixe, (pdf, bool(mot_de_passe)))
            print(f"PDF écrit{', protégé par mot de passe' if mot_de_passe else ''} ({taille:.1f} Mo) : {export}")
        elif proteger:
            erreur("impression impossible (Chrome, Edge ou Chromium nécessaire) : aucun PDF protégé créé.")
        else:
            ecrire(dossier / "document.html", contenu)
            print("Pas de navigateur utilisable : ouvrir le document.html du dossier du cours et l'imprimer en PDF.")


if __name__ == "__main__":
    main()
