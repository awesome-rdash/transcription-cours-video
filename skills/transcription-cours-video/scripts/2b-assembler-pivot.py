"""Réunit les lots rédigés et contrôlés dans pivot.json, que lisent les exports.

2b-assembler-pivot.py <cours>
"""

import argparse

from phase2b.pivot.assembler_pivot import assembler
from texte_de_travail.contenu_du_cours import Cours


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("dossier")
    args = analyseur.parse_args()
    assembler(Cours(args.dossier))


if __name__ == "__main__":
    main()
