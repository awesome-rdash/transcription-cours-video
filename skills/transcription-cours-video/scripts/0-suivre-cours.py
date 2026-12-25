"""Dossiers de cours et registre des cours déjà faits.

1-recuperer-video.py lister <url|dossier> | 0-suivre-cours.py lister     tableau ✅ 🟠 🔴
0-suivre-cours.py creer     <dossier de travail>  < fiche.json           crée le dossier du cours
0-suivre-cours.py completer <cours>               < fiche.json           ajoute ou corrige des informations
0-suivre-cours.py montrer   <cours>                                      ses règles, son niveau, ses exports voulus
"""

import argparse
import json
import sys

from dossier_du_cours.creer_cours import creer
from dossier_du_cours.dossier_des_regles import dossier_des_regles
from dossier_du_cours.exports_voulus import lire_exports
from dossier_du_cours.fiche_du_cours import completer, lire_fiche
from dossier_du_cours.niveau_de_relecture import niveau_du_cours
from dossier_du_cours.registre_des_cours import REGISTRE, tableau
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import lire_json


def lire_entree():
    try:
        return json.load(sys.stdin)
    except json.JSONDecodeError as e:
        erreur(f"JSON attendu sur l'entrée standard ({e}).")


def afficher_cours(dossier):
    """Ce que l'orchestrateur donne ensuite aux agents, ou lance."""
    infos = lire_fiche(dossier)
    print(f"<regles> : {dossier_des_regles(infos).as_posix()}")
    print(f"Niveau de relecture : {niveau_du_cours(infos)}")
    print(f"Exports voulus : {json.dumps(lire_exports(dossier), ensure_ascii=False)}")


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["lister", "creer", "completer", "montrer"])
    analyseur.add_argument("dossier", nargs="?")
    args = analyseur.parse_args()

    if args.action != "lister" and not args.dossier:
        erreur("indiquer le dossier.")
    if args.action == "lister":
        print(tableau(lire_entree(), lire_json(REGISTRE, {})))
    elif args.action == "creer":
        dossier, nouveau = creer(args.dossier, lire_entree())
        print(f"{'Créé' if nouveau else 'Déjà commencé ou fait, dossier repris'} : {dossier}")
        afficher_cours(dossier)
    elif args.action == "montrer":
        afficher_cours(args.dossier)
    else:
        perime = completer(args.dossier, lire_entree())
        print("Informations mises à jour.")
        if perime:
            print("pivot.json ne les a pas encore : relancer 2b-assembler-pivot.py, puis les exports.")
        afficher_cours(args.dossier)


if __name__ == "__main__":
    main()
