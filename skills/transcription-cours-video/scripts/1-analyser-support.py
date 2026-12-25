"""Remplace les captures de la vidéo par les pages du support projeté (PDF, PPTX, PPT, ODP), plus nettes.

    1-analyser-support.py remplacer <cours> <fichier> [<fichier> ...]   après 1-extraire-diapos.py
    1-analyser-support.py page      <cours> 3 7                         prend la page du support pour ces diapos
    1-analyser-support.py capture   <cours> 3 7                         remet la capture de la vidéo pour ces diapos

Seules les pages identiques à la capture sont prises d'office. Une page qui diffère par endroits (annotation, chiffre
changé, animation en cours, caméra dans un coin) est seulement proposée. Captures, pages et support restent dans
sources/.
"""

import argparse

from phase1.support.choisir_page_ou_capture import choisir
from phase1.support.remplacer_captures import annoncer, remplacer
from socle.console_du_script import erreur


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["remplacer", "page", "capture"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("elements", nargs="+")
    args = analyseur.parse_args()

    if args.action == "remplacer":
        annoncer(*remplacer(args.dossier, args.elements))
        return
    if not all(x.isdigit() for x in args.elements):
        erreur("donner les numéros des diapos, par exemple : 3 7.")
    print("Images changées :", choisir(args.dossier, {int(x) for x in args.elements}, args.action) or "aucune")


if __name__ == "__main__":
    main()
