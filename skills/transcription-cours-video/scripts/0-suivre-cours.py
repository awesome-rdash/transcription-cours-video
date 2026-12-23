"""Dossiers de cours et registre des cours déjà faits.

1-recuperer-video.py lister <url|dossier> | 0-suivre-cours.py lister     tableau ✅ 🟠 🔴
0-suivre-cours.py creer     <dossier de travail>  < infos.json           crée le dossier du cours
0-suivre-cours.py completer <cours>               < infos.json           ajoute ou corrige des informations
"""

import argparse
import json
import sys

from cours.creation import completer, creer
from cours.registre import REGISTRE, tableau
from socle.console import erreur
from socle.fichiers import lire_json


def lire_entree():
    try:
        return json.load(sys.stdin)
    except json.JSONDecodeError as e:
        erreur(f"JSON attendu sur l'entrée standard ({e}).")


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["lister", "creer", "completer"])
    analyseur.add_argument("dossier", nargs="?")
    args = analyseur.parse_args()

    if args.action != "lister" and not args.dossier:
        erreur("indiquer le dossier.")
    if args.action == "lister":
        print(tableau(lire_entree(), lire_json(REGISTRE, {})))
    elif args.action == "creer":
        dossier, nouveau = creer(args.dossier, lire_entree())
        print(f"{'Créé' if nouveau else 'Déjà commencé ou fait, dossier repris'} : {dossier}")
    else:
        completer(args.dossier, lire_entree())
        print("Informations mises à jour.")


if __name__ == "__main__":
    main()
