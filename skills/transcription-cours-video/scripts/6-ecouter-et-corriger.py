"""Relecture humaine, dans une page : la personne tranche les doutes, ou écoute tout le cours et corrige le texte.

    6-ecouter-et-corriger.py ouvrir    <cours> [--doutes] [--navigateur]   sert la page jusqu'à « J'ai fini »
    6-ecouter-et-corriger.py reprendre <cours> [--par "Nom"]               reporte ses corrections et ses réponses

--doutes : montre seulement les diapos qui ont un point à trancher.

La page ne sort pas de la machine. Tout est enregistré au fur et à mesure dans travail/ecoute.json :
relancer « ouvrir » reprend où la personne s'était arrêtée.
"""

import argparse

from cours.dossier import Cours
from ecoute.report import reprendre
from ecoute.serveur import ouvrir


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["ouvrir", "reprendre"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("--doutes", action="store_true", help="seulement les points à trancher")
    analyseur.add_argument("--navigateur", action="store_true", help="ouvrir dans le navigateur habituel")
    analyseur.add_argument("--par", help="nom de la personne qui a écouté")
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.action == "ouvrir":
        ouvrir(c, args.navigateur, args.doutes)
    else:
        reprendre(c, args.par)


if __name__ == "__main__":
    main()
