"""Liste les vidéos, récupère l'audio, la vidéo ou des sous-titres existants.

    1-recuperer-video.py lister <url YouTube|dossier|fichier>    JSON, à donner à 0-suivre-cours.py lister
    1-recuperer-video.py audio  <cours> <source> [--debut S --duree S]
    1-recuperer-video.py video  <cours> <source> [--debut S --duree S]
    1-recuperer-video.py page   <cours> [--debut S --duree S]    tout d'un coup, depuis le presse-papiers :
                                                                 {"audio": url, "videos": [{"url", "segments"}],
                                                                  "diapos": [{"t", "titre", "texte"}]}
    1-recuperer-video.py sous-titres <cours> <fichier .vtt/.srt|url YouTube> [--langue fr]
    1-recuperer-video.py nettoyer <cours>    à la fin, si la personne ne garde pas la vidéo ; l'audio reste toujours

<source> : un fichier, une adresse YouTube, « - » (adresse d'un flux lue sur l'entrée
standard) ou « presse-papiers » (adresse lue dans le presse-papiers, puis effacée).
L'adresse d'un flux peut s'ouvrir sans connexion : elle n'est ni écrite ni affichée.
"""

import argparse
import json

from dossier_du_cours.fiche_du_cours import lire_fiche
from phase1.recuperation.lire_page_panopto import recuperer_page
from phase1.recuperation.lire_sous_titres import importer_sous_titres
from phase1.recuperation.lister_videos import lister
from phase1.recuperation.recuperer_piste import lire_adresse, recuperer
from phase1.recuperation.supprimer_video import nettoyer
from socle.console_du_script import erreur


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["lister", "audio", "video", "page", "sous-titres", "nettoyer"])
    analyseur.add_argument("cible")
    analyseur.add_argument("source", nargs="?")
    analyseur.add_argument("--debut", type=float, default=0)
    analyseur.add_argument("--duree", type=float)
    analyseur.add_argument("--langue", default="fr")
    args = analyseur.parse_args()

    if args.action == "lister":
        print(json.dumps(lister(args.cible), ensure_ascii=False))
        return
    lire_fiche(args.cible)  # refuse un dossier qui n'est pas un cours
    if not (args.source or args.action in ("page", "nettoyer")):
        erreur("indiquer la source, après le dossier du cours.")
    if args.action == "nettoyer":
        print("Supprimés :", ", ".join(nettoyer(args.cible)) or "rien")
    elif args.action == "sous-titres":
        n, origine = importer_sous_titres(args.cible, args.source, args.langue)
        print(f"{n} passages importés, sous-titres {origine}. La transcription les prendra tels quels.")
    elif args.action == "page":
        recuperer_page(args.cible, args.debut, args.duree)
    else:
        recuperer(args.cible, args.action, lire_adresse(args.source), args.debut, args.duree)


if __name__ == "__main__":
    main()
