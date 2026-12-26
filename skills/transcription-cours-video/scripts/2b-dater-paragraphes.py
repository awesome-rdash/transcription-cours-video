"""Note quand chaque paragraphe du texte rédigé est dit, pour que le site l'allume pendant l'écoute.

2b-dater-paragraphes.py preparer    <cours> <lot>    écrit la fiche du lot à lire ; dit s'il n'y a rien à dater
2b-dater-paragraphes.py enregistrer <cours> <lot>    vérifie les heures reçues sur l'entrée standard, puis les garde
"""

import argparse
import sys

from phase2b.heures.ecrire_fiche_a_dater import ecrire_fiche
from phase2b.heures.noter_heures import noter
from socle.console_du_script import erreur
from texte_de_travail.contenu_du_cours import Cours


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["preparer", "enregistrer"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("lot")
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.lot not in [f.stem for f in c.lots]:
        erreur(f"lot {args.lot} inconnu : {', '.join(f.stem for f in c.lots) or 'aucun lot'}.")
    if manquants := [f.name for f in c.morceaux("redige.md") if not f.exists()]:
        erreur(f"il manque : {', '.join(manquants)}. Les heures se notent une fois tout le cours rédigé et relu.")
    if args.action == "preparer":
        fiche, combien = ecrire_fiche(c, args.lot)
        print(f"À dater : {combien} paragraphes, dans {fiche}." if fiche else f"Lot {args.lot} : rien à dater.")
        return
    a_corriger, a_regarder = noter(c, args.lot, sys.stdin.read())
    if a_corriger:
        erreur("rien n'est enregistré. À corriger, puis tout redonner :\n- " + "\n- ".join(a_corriger))
    print(f"Lot {args.lot} : heures enregistrées.")
    for x in a_regarder:
        print(f"À regarder : {x}")


if __name__ == "__main__":
    main()
