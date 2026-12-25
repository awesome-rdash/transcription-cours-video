"""Seconde écoute, par Whisper, des passages à trancher : 30 s autour de chacun.

    2b-reecouter-passages.py <cours> [--moments "32:34, 1:02:12"] [--appareil cpu|cuda]

Sans --moments, tous les points à trancher.
Options : --langue fr, --mots "terme, nom propre, ...", --modele (sinon, celui de la transcription)
Une seule transcription à la fois sur la machine : une autre attend son tour.
"""

import argparse

from phase2a.transcription.attendre_tour_whisper import tour
from phase2a.transcription.choix_du_premier_lancement import choix_du_premier_lancement
from phase2b.reecouter_passages import relire
from socle.chemins_du_skill import MAISON
from socle.fichiers_de_donnees import lire_json
from socle.horodatages_affiches import en_secondes


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("dossier")
    analyseur.add_argument("--moments", help="moments à réécouter, sinon tous les points à trancher")
    analyseur.add_argument("--appareil", choices=["cpu", "cuda"])
    analyseur.add_argument("--modele")
    analyseur.add_argument("--langue")
    analyseur.add_argument("--mots")
    args = analyseur.parse_args()

    moments = [en_secondes(m) for m in (args.moments or "").split(",") if m.strip()]
    reglages = lire_json(MAISON / "reglages.json", {})
    appareil = args.appareil or reglages.get("appareil") or "cpu"
    with tour():
        # Lu une fois son tour venu : l'état a pu changer.
        etat = choix_du_premier_lancement(args.dossier, args.modele, args.langue, args.mots)
        etat["modele"] = args.modele or etat["modele"]
        relire(args.dossier, etat, appareil, reglages, moments)


if __name__ == "__main__":
    main()
