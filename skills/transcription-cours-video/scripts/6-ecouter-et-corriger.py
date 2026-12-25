"""Relecture humaine, dans une page : la personne tranche les doutes, ou écoute tout le cours et corrige le texte.

    6-ecouter-et-corriger.py ouvrir     <cours> [--doutes] [--navigateur]   sert la page jusqu'à « J'ai fini »
    6-ecouter-et-corriger.py reprendre  <cours> [--par "Nom"]               reporte ses corrections et ses réponses
    6-ecouter-et-corriger.py accueil [--navigateur]                         sert la liste de tous les cours à écouter
    6-ecouter-et-corriger.py avancement                                     cours finis à reprendre, cours en cours
    6-ecouter-et-corriger.py raccourci                                      raccourci sur le Bureau vers cette liste

--doutes : montre seulement les diapos qui ont un point à trancher. Sans elle, un cours de niveau 1 passe au niveau 2.

La page ne sort pas de la machine. Tout est enregistré au fur et à mesure dans travail/ecoute.json :
relancer « ouvrir », ou cliquer sur le cours dans la liste, reprend où la personne s'était arrêtée.
"""

import argparse

from ecoute.accueil import accueillir
from ecoute.avancement import afficher
from ecoute.raccourci import poser
from ecoute.report import reprendre
from ecoute.serveur import ouvrir
from socle.console import erreur
from texte_de_travail.contenu_du_cours import Cours


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["ouvrir", "reprendre", "accueil", "avancement", "raccourci"])
    analyseur.add_argument("dossier", nargs="?")
    analyseur.add_argument("--doutes", action="store_true", help="seulement les points à trancher")
    analyseur.add_argument("--navigateur", action="store_true", help="ouvrir dans le navigateur habituel")
    analyseur.add_argument("--par", help="nom de la personne qui a écouté")
    args = analyseur.parse_args()

    if args.action in ("ouvrir", "reprendre") and not args.dossier:
        erreur("indiquer le dossier du cours.")
    if args.action == "ouvrir":
        ouvrir(Cours(args.dossier), args.navigateur, args.doutes)
    elif args.action == "reprendre":
        reprendre(Cours(args.dossier), args.par)
    elif args.action == "accueil":
        accueillir(args.navigateur)
    elif args.action == "avancement":
        afficher()
    else:
        poser()


if __name__ == "__main__":
    main()
