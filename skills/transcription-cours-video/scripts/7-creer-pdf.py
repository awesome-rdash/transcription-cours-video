"""Fait document.pdf à partir des fichiers assemblés à l'étape 5.

    7-creer-pdf.py <cours> [--proteger]

Refuse tant qu'un doute ou un écart n'a pas été tranché (6-trancher-doutes.py lister), ou que ce que la personne a
écrit dans la page n'est pas reporté (6-ecouter-et-corriger.py reprendre), ou que la relecture complète n'est pas notée.
Imprime avec Chrome, Edge ou Chromium, sans fenêtre. Sans navigateur, laisse document.html à imprimer.
--proteger : l'utilisateur tape un mot de passe dans une fenêtre. Il n'est ni affiché ni enregistré.
"""

import argparse
from pathlib import Path

from pdf.document import page_html
from pdf.impression import produire
from pdf.protection import demander_mot_de_passe
from socle.console import erreur
from socle.fichiers import ecrire, lire_json


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("dossier")
    analyseur.add_argument("--proteger", action="store_true")
    args = analyseur.parse_args()

    dossier = Path(args.dossier).resolve()
    contenu = page_html(dossier)
    proteger = args.proteger or lire_json(dossier / "travail" / "infos.json", {}).get("pdf") == "protégé"
    mot_de_passe = demander_mot_de_passe() if proteger else None
    if proteger and not mot_de_passe:
        erreur("pas de mot de passe donné : aucun PDF créé.")

    sortie = dossier / "document.pdf"
    if produire(contenu, sortie, mot_de_passe):
        mention = ", protégé par mot de passe" if mot_de_passe else ""
        print(f"document.pdf écrit{mention} ({sortie.stat().st_size / 1e6:.1f} Mo).")
    elif proteger:
        erreur("impression impossible (Chrome, Edge ou Chromium nécessaire) : aucun PDF protégé créé.")
    else:
        ecrire(dossier / "document.html", contenu)
        print("Pas de navigateur utilisable : ouvrir document.html et l'imprimer en PDF.")


if __name__ == "__main__":
    main()
