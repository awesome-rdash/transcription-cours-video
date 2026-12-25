"""Contrôle les lots rédigés et les réunit.

5-controler-et-assembler.py controler   <cours>            diapos, liens, marques, chiffres
5-controler-et-assembler.py assembler   <cours>            écrit pivot.json, que lisent les exports
5-controler-et-assembler.py echantillon <cours> [--n 10]   passages au hasard, à retrouver dans le texte rédigé
"""

import argparse
import sys

from redaction.assemblage import assembler
from redaction.controles.ensemble import controler
from redaction.echantillon import echantillon
from texte_de_travail.contenu_du_cours import Cours


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["controler", "assembler", "echantillon"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("--n", type=int, default=10)
    analyseur.add_argument("--graine", type=int)
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.action == "controler":
        sys.exit(0 if controler(c) else 1)
    elif args.action == "assembler":
        assembler(c)
    else:
        echantillon(c, args.n, args.graine)


if __name__ == "__main__":
    main()
