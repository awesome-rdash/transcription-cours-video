"""Écrit le dossier d'export d'un cours à partir de pivot.json, ou le livre ailleurs.

    3-exporter-dossier.py <cours>                              fichier des cartes, images, audio, vidéo, données
    3-exporter-dossier.py <cours> <destination> [--pdf-seul] [--complet]     une copie, sur une clé par exemple

Refuse si le cours a changé depuis son assemblage. Un cours provisoire s'exporte : ses fichiers le disent dedans, et
le PDF dans son nom. --definitif : refuser alors, et dire ce qui reste à faire.
Le PDF se fait à part (3-exporter-pdf.py) ; déjà fait, il est repris, sauf s'il est plus ancien que pivot.json.
Avec une destination : ni audio ni vidéo, sauf --complet. --pdf-seul : le PDF, et rien d'autre.
--copier-la-video : si le disque ne permet pas de lien vers la vidéo, la copier quand même dans le dossier d'export.
"""

import argparse
from pathlib import Path

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.exports_voulus import lire_exports, noter_exports, racine_des_exports
from dossier_du_cours.refuser_pivot_perime import refuser_pivot_perime
from phase3.dossier.choisir_dossier_export import choisir_dossier
from phase3.dossier.copier_dossier_export import choisir_cible, livrer, livrer_pdf
from phase3.dossier.ecrire_dossier_export import ecrire_dossier
from phase3.dossier.lire_donnees_exportees import pdf_a_jour
from phase3.dossier.nommer_fichiers_export import prefixe_du_dossier
from pivot_du_cours.lire_pivot import lire_pivot
from pivot_du_cours.refuser_provisoire import refuser_provisoire
from socle.console_du_script import erreur


def exporter(dossier, pivot, voulus, copier_la_video):
    export = choisir_dossier(racine_des_exports(voulus, pivot["cours"]), pivot, voulus.get("dossier"))
    noter_exports(dossier, dossier=str(export))
    export.mkdir(parents=True, exist_ok=True)
    pdf = pdf_a_jour(export, pivot["id"], chemins_du_cours(dossier).pivot)
    prefixe = prefixe_du_dossier(pivot["cours"], export)
    ecrire_dossier(dossier, pivot, export, prefixe, pdf, copier_la_video=copier_la_video)
    print("Exporté :", export)


def livrer_ailleurs(dossier, pivot, voulus, destination, pdf_seul, complet):
    export = Path(voulus.get("dossier") or dossier)
    pdf = pdf_a_jour(export, pivot["id"], chemins_du_cours(dossier).pivot)
    if not pdf and (pdf_seul or voulus.get("pdf")):
        erreur("le PDF de ce cours n'est pas encore produit, ou n'est plus à jour : le créer d'abord.")
    cible, livraisons = choisir_cible(pivot, destination, voulus.get("livraisons", []), pdf_seul)
    noter_exports(dossier, livraisons=livraisons)
    if pdf_seul:
        livrer_pdf(pdf[0], cible, livraisons)
    else:
        livrer(dossier, pivot, cible, pdf, complet)
    print("Livré :", cible)


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("dossier")
    analyseur.add_argument("destination", nargs="?")
    analyseur.add_argument("--pdf-seul", action="store_true")
    analyseur.add_argument("--complet", action="store_true")
    analyseur.add_argument("--definitif", action="store_true")
    analyseur.add_argument("--copier-la-video", action="store_true")
    args = analyseur.parse_args()

    dossier = Path(args.dossier).resolve()
    pivot, voulus = lire_pivot(chemins_du_cours(dossier).pivot), lire_exports(dossier)
    refuser_pivot_perime(dossier)
    if args.definitif:
        refuser_provisoire(pivot)
    if args.destination:
        livrer_ailleurs(dossier, pivot, voulus, args.destination, args.pdf_seul, args.complet)
    elif args.pdf_seul or args.complet:
        erreur("indiquer où livrer.")
    else:
        exporter(dossier, pivot, voulus, args.copier_la_video)


if __name__ == "__main__":
    main()
