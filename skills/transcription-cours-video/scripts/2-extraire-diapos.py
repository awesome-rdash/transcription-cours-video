"""Une image par diapo, avec son horodatage.

    2-extraire-diapos.py detecter    <cours> [vidéo] [--seuil 0.04]   cherche les changements d'image
    2-extraire-diapos.py horodatages <cours> [vidéo] [< liste.json]   part des horodatages de la plateforme
    2-extraire-diapos.py titrer      <cours>  < titres.json           {"1": "Titre", "2": null}, null = pas une
                                                                      diapo, fondue dans la précédente
Horodatages : travail/horodatages.json (1-recuperer-video.py page), sinon [{"t": 12.5, "titre": "", "texte": ""}, ...]
Sans <vidéo> : celles récupérées par « 1-recuperer-video.py page », calées sur l'audio.
"""

import argparse
import json
import sys
from pathlib import Path

from diapos.calage import lire_sources
from diapos.detection import SEUIL
from diapos.extraction import depuis_horodatages, depuis_images, enregistrer
from diapos.titres import titrer
from socle.console import erreur
from socle.fichiers import lire_json


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["detecter", "horodatages", "titrer"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("video", nargs="?")
    analyseur.add_argument("--seuil", type=float, default=SEUIL)
    args = analyseur.parse_args()

    travail = Path(args.dossier) / "travail"
    if not (travail / "infos.json").exists():
        erreur("indiquer un dossier créé par 0-suivre-cours.py.")
    if any((travail / "lots").glob("*.redige.md")):
        erreur("la rédaction a commencé : changer les diapos décalerait les numéros.")
    if args.action == "titrer":
        print(f"{len(titrer(args.dossier, json.load(sys.stdin)))} diapos titrées.")
        return

    sources = lire_sources(args.dossier, args.video)
    if args.action == "detecter":
        changements, diapos, images = depuis_images(sources, args.seuil)
    else:
        recu = lire_json(travail / "horodatages.json") or {"diapos": json.load(sys.stdin)}
        duree = lire_json(travail / "infos.json").get("duree") or 0
        changements, diapos, images = depuis_horodatages(sources, recu["diapos"], duree)
    faites = enregistrer(args.dossier, diapos, images)
    print(f"{changements} changements, {len(diapos)} diapos gardées.")
    if sans := [d["n"] for d in diapos if not d["image"]]:
        print(f"Sans image : diapos {sans}")
    print("Planches à lire dans travail/ :", ", ".join(faites) or "aucune (pas d'image)")


if __name__ == "__main__":
    main()
