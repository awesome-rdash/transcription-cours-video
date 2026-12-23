"""Transcription locale avec faster-whisper, qui reprend après une coupure.

    3-transcrire-audio.py tester <cours> [--appareil cpu|cuda] [--debut S]   90 s : qualité et durée estimée
    3-transcrire-audio.py lancer <cours> [--appareil cpu|cuda]               cours entier, ou suite d'un cours coupé
    3-transcrire-audio.py relire <cours> [--moments "32:34, 1:02:12"]        réécoute les points à trancher

Options : --langue fr (détectée sinon), --mots "terme, nom propre, ...", --modele (sinon, celui du cours)
Chaque passage est écrit dans travail/segments.jsonl dès qu'il est prêt.
"""

import argparse
from pathlib import Path

from socle.chemins import MAISON
from socle.fichiers import lire_json
from transcription.essai import tester
from transcription.lancement import lancer
from transcription.modele import modele_du_cours
from transcription.relecture import en_secondes, relire


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["tester", "lancer", "relire"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("--appareil", choices=["cpu", "cuda"])
    analyseur.add_argument("--modele")
    analyseur.add_argument("--langue")
    analyseur.add_argument("--mots")
    analyseur.add_argument("--debut", type=float)
    analyseur.add_argument("--moments", help="moments à réécouter, sinon tous les points à trancher")
    args = analyseur.parse_args()

    reglages = lire_json(MAISON / "reglages.json", {})
    # Une reprise garde les choix du premier lancement.
    etat = lire_json(Path(args.dossier) / "travail" / "transcription.json", {})
    etat["modele"] = etat.get("modele") or args.modele or modele_du_cours(args.dossier)
    etat["langue"] = etat.get("langue") or args.langue
    etat["mots_donnes"] = args.mots or etat.get("mots_donnes")
    appareil = args.appareil or reglages.get("appareil") or "cpu"
    if args.action == "tester":
        tester(args.dossier, etat, appareil, reglages, args.debut)
    elif args.action == "relire":
        etat["modele"] = args.modele or etat["modele"]
        relire(
            args.dossier,
            etat,
            appareil,
            reglages,
            [en_secondes(m) for m in (args.moments or "").split(",") if m.strip()],
        )
    else:
        lancer(args.dossier, etat, appareil, reglages)


if __name__ == "__main__":
    main()
