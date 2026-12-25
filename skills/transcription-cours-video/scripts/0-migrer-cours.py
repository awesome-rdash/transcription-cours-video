"""Fait passer les cours de l'ancien rangement (travail/infos.json) au nouveau (fiche.json, sources/).

    0-migrer-cours.py [simuler]                    ce qui serait fait, cours par cours ; n'écrit rien
    0-migrer-cours.py appliquer                    sauvegarde les petits fichiers, puis migre ; se relance si coupé
    0-migrer-cours.py verifier                     compare à la sauvegarde ; code 1 si quelque chose manque
    0-migrer-cours.py annuler                      remet chaque cours comme avant
    0-migrer-cours.py nettoyer-anciens-produits    range texte-redige.md, resume.md… dans la sauvegarde

Sans <cours>, tous ceux du registre ; sinon : 0-migrer-cours.py appliquer <cours>...
--perimetre X : pour les cours qui n'en ont pas, si les réglages en ont plusieurs.
--malgre-les-changements : annuler même un cours modifié depuis. Ses versions changées vont dans la sauvegarde.
"""

import argparse
import sys
from functools import cache
from pathlib import Path

from dossier_du_cours.annuler_migration import annuler
from dossier_du_cours.choisir_cours_a_migrer import choisir_perimetre, cours_du_registre, lire_fiche_avant_ou_apres
from dossier_du_cours.migrer_ancien_rangement import migrer
from dossier_du_cours.nettoyer_anciens_produits import nettoyer
from dossier_du_cours.raconter_migration import dire_les_laisses, pour_chacun, simuler
from dossier_du_cours.registre_des_cours import REGISTRE, statut
from dossier_du_cours.sauvegarder_petits_fichiers import ouvrir_sauvegarde
from dossier_du_cours.travaux_en_cours import refuser_travaux_en_cours
from dossier_du_cours.verifier_migration import verifier_avec
from phase2b.pivot.comparer_texte_d_avant import comparer_texte
from socle.fichiers_de_donnees import lire_json


def etat(ident, registre):
    try:
        return statut(ident, registre, lire_fiche_avant_ou_apres)
    except ValueError:  # fiche illisible : son cours le dira, les autres se font
        return "?"


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = ["simuler", "appliquer", "verifier", "annuler", "nettoyer-anciens-produits"]
    analyseur.add_argument("action", nargs="?", choices=actions, default="simuler")
    analyseur.add_argument("cours", nargs="*", type=Path)
    analyseur.add_argument("--perimetre")
    analyseur.add_argument("--malgre-les-changements", action="store_true")
    args = analyseur.parse_args()

    registre = lire_json(REGISTRE, {})
    etats = {i: etat(i, registre) for i in registre}
    presents, absents = cours_du_registre(registre)
    dossiers = args.cours or presents
    perimetre = None
    if args.action in ("simuler", "appliquer"):
        perimetre = choisir_perimetre(args.perimetre)
    if args.action not in ("simuler", "verifier"):
        refuser_travaux_en_cours()

    if args.action == "simuler":
        bien = simuler(dossiers, perimetre)
    elif args.action == "appliquer":
        sauvegarde = cache(lambda: ouvrir_sauvegarde(etats))  # ouverte au premier cours à migrer, s'il y en a un
        bien = pour_chacun(dossiers, lambda d: migrer(d, perimetre, sauvegarde))
    elif args.action == "verifier":
        bien = pour_chacun(dossiers, verifier_avec(registre, etats, comparer_texte))
    elif args.action == "annuler":
        bien = pour_chacun(dossiers, lambda d: annuler(d, args.malgre_les_changements))
    else:
        bien = pour_chacun(dossiers, nettoyer)
    if not args.cours:
        dire_les_laisses(presents, absents)
    sys.exit(0 if bien else 1)


if __name__ == "__main__":
    main()
