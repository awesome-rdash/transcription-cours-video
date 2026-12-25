"""Contrôle les lots rédigés.

2b-controler-lots.py controler   <cours>            diapos, liens, marques, chiffres
2b-controler-lots.py echantillon <cours> [--n 10]   passages au hasard, à retrouver dans le texte rédigé
"""

import argparse
import sys

from phase2b.controles.controler_lots_rediges import controler
from phase2b.controles.tirer_echantillon import echantillon
from texte_de_travail.contenu_du_cours import Cours


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["controler", "echantillon"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("--n", type=int, default=10)
    analyseur.add_argument("--graine", type=int)
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.action == "controler":
        sys.exit(0 if controler(c) else 1)
    echantillon(c, args.n, args.graine)


if __name__ == "__main__":
    main()
