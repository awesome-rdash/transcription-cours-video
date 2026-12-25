"""Transcription locale avec faster-whisper, qui reprend après une coupure.

    2a-transcrire-audio.py tester <cours> [--appareil cpu|cuda] [--debut S]   90 s : qualité et durée estimée
    2a-transcrire-audio.py lancer <cours> [--appareil cpu|cuda]               cours entier, ou suite d'un cours coupé

Options : --langue fr (détectée sinon), --mots "terme, nom propre, ...", --modele (sinon, celui du cours)
Chaque passage est écrit dans travail/segments.jsonl dès qu'il est prêt.
Avec des sous-titres déjà importés (1-recuperer-video.py), « lancer » les prend, sans rien transcrire.
Une seule transcription à la fois sur la machine : une autre attend son tour.
"""

import argparse

from phase2a.transcription.attendre_tour_whisper import tour
from phase2a.transcription.choix_du_premier_lancement import choix_du_premier_lancement
from phase2a.transcription.essayer_transcription import tester
from phase2a.transcription.lancer_transcription import lancer
from phase2a.transcription.segments_depuis_sous_titres import prendre_sous_titres
from socle.chemins_du_skill import MAISON
from socle.fichiers_de_donnees import lire_json


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["tester", "lancer"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("--appareil", choices=["cpu", "cuda"])
    analyseur.add_argument("--modele")
    analyseur.add_argument("--langue")
    analyseur.add_argument("--mots")
    analyseur.add_argument("--debut", type=float)
    args = analyseur.parse_args()

    if args.action == "lancer" and prendre_sous_titres(args.dossier):
        return
    reglages = lire_json(MAISON / "reglages.json", {})
    appareil = args.appareil or reglages.get("appareil") or "cpu"
    with tour():
        # Lu une fois son tour venu : l'état a pu changer.
        etat = choix_du_premier_lancement(args.dossier, args.modele, args.langue, args.mots)
        if args.action == "tester":
            tester(args.dossier, etat, appareil, reglages, args.debut)
        else:
            lancer(args.dossier, etat, appareil, reglages)


if __name__ == "__main__":
    main()
