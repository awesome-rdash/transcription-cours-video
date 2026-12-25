"""Une image par diapo, avec son horodatage.

    1-extraire-diapos.py detecter    <cours> [vidéo] [--seuil 0.04]   cherche les changements d'image
    1-extraire-diapos.py horodatages <cours> [vidéo] [< liste.json]   part des horodatages de la plateforme
    1-extraire-diapos.py titrer      <cours>  < titres.json           {"1": "Titre", "2": null}, null = pas une
                                                                      diapo, fondue dans la précédente
Horodatages : sources/horodatages.json (1-recuperer-video.py page), sinon [{"t": 12.5, "titre": "", "texte": ""}, ...]
Sans <vidéo> : celles récupérées par « 1-recuperer-video.py page », calées sur l'audio.
"""

import argparse
import json
import sys

from dossier_du_cours.avancement_du_cours import redaction_commencee
from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.fiche_du_cours import lire_fiche
from phase1.diapos.caler_instants_video import lire_sources
from phase1.diapos.detecter_changements_image import SEUIL
from phase1.diapos.extraire_images_diapos import depuis_horodatages, depuis_images, enregistrer
from phase1.diapos.titrer_diapos import titrer
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import lire_json


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["detecter", "horodatages", "titrer"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("video", nargs="?")
    analyseur.add_argument("--seuil", type=float, default=SEUIL)
    args = analyseur.parse_args()

    infos = lire_fiche(args.dossier)
    if redaction_commencee(args.dossier):
        erreur("la rédaction a commencé : changer les diapos décalerait les numéros.")
    if args.action == "titrer":
        print(f"{len(titrer(args.dossier, json.load(sys.stdin)))} diapos titrées.")
        return

    sources = lire_sources(args.dossier, args.video)
    if args.action == "detecter":
        changements, diapos, images = depuis_images(sources, args.seuil)
    else:
        recu = lire_json(chemins_du_cours(args.dossier).horodatages) or {"diapos": json.load(sys.stdin)}
        changements, diapos, images = depuis_horodatages(sources, recu["diapos"], infos.get("duree") or 0)
    faites = enregistrer(args.dossier, diapos, images)
    print(f"{changements} changements, {len(diapos)} diapos gardées.")
    if sans := [d["n"] for d in diapos if not d["image"]]:
        print(f"Sans image : diapos {sans}")
    print("Planches à lire dans sources/ :", ", ".join(faites) or "aucune (pas d'image)")


if __name__ == "__main__":
    main()
