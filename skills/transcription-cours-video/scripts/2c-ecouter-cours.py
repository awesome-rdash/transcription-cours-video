"""Relecture humaine, dans une page : la personne tranche les doutes, ou écoute tout le cours et corrige le texte.

    2c-ecouter-cours.py ouvrir     <cours> [--doutes] [--navigateur]   sert la page jusqu'à « J'ai fini »
    2c-ecouter-cours.py reprendre  <cours> [--par "Nom"]               reporte ses corrections et ses réponses
    2c-ecouter-cours.py accueil [--navigateur]                         sert la liste de tous les cours à écouter
    2c-ecouter-cours.py avancement                                     cours finis à reprendre, cours en cours
    2c-ecouter-cours.py raccourci                                      raccourci sur le Bureau vers cette liste

--doutes : montre seulement les diapos qui ont un point à trancher. Sans elle, un cours de niveau 1 passe au niveau 2.

La page ne sort pas de la machine. Tout est enregistré au fur et à mesure dans travail/ecoute.json :
relancer « ouvrir », ou cliquer sur le cours dans la liste, reprend où la personne s'était arrêtée.
"""

import argparse

from phase2c.ecoute.avancement_des_ecoutes import afficher
from phase2c.ecoute.page_accueil_ecoutes import accueillir
from phase2c.ecoute.poser_raccourci_bureau import poser
from phase2c.ecoute.reporter_retours_ecoute import reprendre
from phase2c.ecoute.serveur_page_ecoute import ouvrir
from socle.console_du_script import erreur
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
