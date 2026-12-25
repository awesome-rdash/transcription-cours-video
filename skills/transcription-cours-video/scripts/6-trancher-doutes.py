"""Doutes et écarts que la personne doit trancher avant une version définitive.

6-trancher-doutes.py lister <cours>                              points numérotés
6-trancher-doutes.py noter  <cours> < {"1": "décision", ...}     note ses décisions
"""

import argparse
import json
import sys

from cours.corrections import a_lever
from redaction.decisions import lever, lister_points
from texte_de_travail.contenu_du_cours import Cours


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["lister", "noter"])
    analyseur.add_argument("dossier")
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.action == "lister":
        lister_points(a_lever(c))
        return
    reste = lever(c, json.load(sys.stdin))
    print(f"Décisions notées. Reste {reste} point(s) à trancher.", end=" ")
    print("Mettre le texte rédigé en accord, puis relancer « controler ».")


if __name__ == "__main__":
    main()
