"""Découpe la transcription en lots à rédiger : transcription-brute.md et travail/lots/NN.md.

2a-decouper-lots.py <cours> [--mots 1800]
"""

import argparse

from phase2a.lots.decouper_en_lots import ecrire_lots
from texte_de_travail.contenu_du_cours import Cours


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("dossier")
    analyseur.add_argument("--mots", type=int, default=1800)
    args = analyseur.parse_args()
    ecrire_lots(Cours(args.dossier), args.mots)


if __name__ == "__main__":
    main()
