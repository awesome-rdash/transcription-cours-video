"""Vérifie ou installe l'environnement Python durable. Bibliothèque standard seulement.

python 0-installer-environnement.py verifier
python 0-installer-environnement.py installer [--nvidia]
"""

import argparse
import json
import sys

from phase0.etat_environnement import etat
from phase0.installer_environnement import installer


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["verifier", "installer"])
    analyseur.add_argument("--nvidia", action="store_true", help="ajoute les bibliothèques de calcul NVIDIA")
    args = analyseur.parse_args()

    if args.action == "installer":
        installer(args.nvidia)
    resultat = etat()
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    sys.exit(0 if resultat["pret"] else 1)


if __name__ == "__main__":
    main()
