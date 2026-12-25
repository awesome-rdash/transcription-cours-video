"""Copie les fichiers finaux, puis supprime la vidéo si on ne la garde pas. L'audio est toujours gardé.

8-livrer-fichiers.py livrer   <cours> <dossier final> [--pdf-seul]   texte rédigé, ses images, résumé et PDF
8-livrer-fichiers.py nettoyer <cours>                                supprime la vidéo
"""

import argparse

from livraison.copie import livrer
from livraison.nettoyage import nettoyer
from socle.console import erreur


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["livrer", "nettoyer"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("final", nargs="?")
    analyseur.add_argument("--pdf-seul", action="store_true")
    args = analyseur.parse_args()

    if args.action == "livrer":
        if not args.final:
            erreur("indiquer le dossier final.")
        print("Livré :", livrer(args.dossier, args.final, args.pdf_seul))
    else:
        print("Supprimés :", ", ".join(nettoyer(args.dossier)) or "rien")


if __name__ == "__main__":
    main()
