"""Vérifie ce que contient chaque vidéo, et compose les cours réels quand le titre affiché est faux.

    3-repartir-cours.py apercu    <cours>...   diapos et paroles par tranche de 5 min, pour comparer au titre
    3-repartir-cours.py confirmer <cours>...   le contenu est bien celui du titre : la rédaction est permise
    3-repartir-cours.py composer  <dossier de travail>  < cours.json   réunit des extraits en un cours

cours.json : {"titre": "", "extraits": [{"cours": "<dossier>", "debut": "1:31:50", "fin": null}], ...}
fin à null : jusqu'au bout de la vidéo. Les autres champs sont ceux d'infos.json (numero, intervenants...).
Composer ne modifie pas les vidéos d'origine. Le relancer corrige les coupures, avant la rédaction seulement.
"""

import argparse
import json
import sys

from repartition.apercu import apercu
from repartition.composition import composer, montrer_coupures
from repartition.confirmation import confirmer
from socle.console import erreur


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["apercu", "confirmer", "composer"])
    analyseur.add_argument("dossiers", nargs="+")
    args = analyseur.parse_args()

    if args.action == "apercu":
        print("\n\n".join(apercu(d) for d in args.dossiers))
    elif args.action == "confirmer":
        print(f"{confirmer(args.dossiers)} vidéo(s) au contenu vérifié.")
    else:
        if len(args.dossiers) > 1:
            erreur("un seul dossier de travail à la fois.")
        try:
            demande = json.load(sys.stdin)
        except json.JSONDecodeError as e:
            erreur(f"JSON attendu sur l'entrée standard ({e}).")
        dossier, extraits = composer(args.dossiers[0], demande)
        print(f"Cours recomposé : {dossier}")
        montrer_coupures(extraits)


if __name__ == "__main__":
    main()
