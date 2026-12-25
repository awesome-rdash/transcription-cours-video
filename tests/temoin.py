"""Sortie témoin : ce que le skill produit pour des cours déjà rédigés, à comparer avant et après un changement.

    temoin.py <cours>... <sortie>          écrit les produits de chaque cours dans <sortie>/<nom du cours>/
    temoin.py --comparer <avant> <après>   dit quels produits diffèrent ; code 1 s'il y en a

Les cours sont des copies, hors du dépôt : ce sont des contenus de tiers, et leurs fichiers assemblés sont récrits.
"""

import argparse
import difflib
import hashlib
import json
import re
from pathlib import Path

from banc import muet
from cours.dossier import Cours
from ecoute.donnees import donnees
from pdf.document import composer
from redaction.assemblage import assembler
from redaction.controles.ensemble import controler

MARKDOWN = ["transcription-brute.md", "texte-redige.md", "resume.md", "corrections.md"]


def empreinte(m):
    """Une image incluse pèse des centaines de Ko : son empreinte suffit à voir qu'elle change."""
    return "data:" + hashlib.sha256(m[0].encode()).hexdigest()


def produits(dossier):
    """{nom: texte}, sans ce qui change à chaque lancement (la date)."""
    _, controle = muet(controler, Cours(dossier))
    muet(assembler, Cours(dossier))
    cours = Cours(dossier)
    html = re.sub(r"data:[\w/+.-]+;base64,[\w+/=]+", empreinte, composer(cours))
    fiche = json.loads((dossier / "fiche-technique.json").read_text(encoding="utf-8"))
    fiche.pop("date")
    pivot = json.loads((dossier / "pivot.json").read_text(encoding="utf-8"))
    pivot["etat"].pop("assemble_le")
    return {
        **{nom: (dossier / nom).read_text(encoding="utf-8") for nom in MARKDOWN},
        "controle.txt": controle,
        "document.html": re.sub(r"PDF créé le [^,<]+", "PDF créé le <date>", html),
        "fiche-technique.json": json.dumps(fiche, ensure_ascii=False, indent=1),
        "pivot.json": json.dumps(pivot, ensure_ascii=False, indent=1),
        "ecoute.json": json.dumps(donnees(cours), ensure_ascii=False, indent=1),
    }


def ecrire(dossiers, sortie):
    for dossier in dossiers:
        cible = sortie / dossier.name
        cible.mkdir(parents=True)  # déjà là : refuser, pour ne pas écraser une référence
        for nom, texte in produits(dossier).items():
            (cible / nom).write_text(texte, encoding="utf-8", newline="\n")
        print(f"{dossier.name} : écrit")


def lire(racine):
    return {f.relative_to(racine).as_posix(): f.read_text(encoding="utf-8") for f in racine.rglob("*") if f.is_file()}


def comparer(avant, apres):
    a, b = lire(avant), lire(apres)
    if not a:
        raise SystemExit(f"{avant} : aucune référence.")
    differents = [nom for nom in sorted(a.keys() | b.keys()) if a.get(nom) != b.get(nom)]
    for nom in differents:
        lignes = difflib.unified_diff(
            a.get(nom, "").splitlines(), b.get(nom, "").splitlines(), "avant", "après", n=0, lineterm=""
        )
        print(f"\n== {nom}", *[x[:300] for x in list(lignes)[:20]], sep="\n")
    print(f"{len(a.keys() | b.keys())} produits, {len(differents)} différent(s).")
    return bool(differents)


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("--comparer", action="store_true")
    analyseur.add_argument("chemins", nargs="+", type=Path)
    args = analyseur.parse_args()
    if len(args.chemins) < 2:
        analyseur.error("il faut au moins deux chemins")
    if args.comparer:
        raise SystemExit(comparer(*args.chemins[:2]))
    ecrire([c.resolve() for c in args.chemins[:-1]], args.chemins[-1])


if __name__ == "__main__":
    main()
