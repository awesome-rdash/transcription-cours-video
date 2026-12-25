"""Sortie témoin : ce que le skill produit pour des cours déjà rédigés, à comparer avant et après un changement.

    temoin.py <cours>... <sortie>          écrit les produits de chaque cours dans <sortie>/<nom du cours>/
    temoin.py --comparer <avant> <après>   dit quels produits diffèrent ; code 1 s'il y en a

Les cours restent hors du dépôt : ce sont des contenus de tiers. Ils ne sont pas touchés, tout se fait dans une copie
temporaire, export compris.
"""

import argparse
import difflib
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path

from banc import muet
from cours.dossier import Cours
from ecoute.donnees import donnees
from pdf.document import composer
from phase3.dossier.ecrire_dossier_export import ecrire_dossier
from pivot_du_cours.lire_pivot import lire_pivot
from redaction.assemblage import assembler
from redaction.controles.ensemble import controler
from socle.fichiers import ecrire_json, lire_json

# Les noms de la comparaison ne suivent pas ceux des exports : une référence ancienne reste lisible.
MARKDOWN = {
    "transcription": "transcription-brute.md",
    "texte": "texte-redige.md",
    "resume": "resume.md",
    "corrections": "corrections.md",
}


def empreinte(m):
    """Une image incluse pèse des centaines de Ko : son empreinte suffit à voir qu'elle change."""
    return "data:" + hashlib.sha256(m[0].encode()).hexdigest()


def produits(dossier, export):
    """{nom: texte}, sans ce qui change à chaque lancement (la date). Compose le PDF même si des points sont ouverts."""
    _, controle = muet(controler, Cours(dossier))
    muet(assembler, Cours(dossier))
    cours = Cours(dossier)
    pivot = lire_pivot(dossier / "pivot.json")
    html = re.sub(r"data:[\w/+.-]+;base64,[\w+/=]+", empreinte, composer(pivot, dossier))
    ecrire_dossier(dossier, pivot, export, "Cours")
    donnees_du_cours = json.loads(next(export.glob("*.json")).read_text(encoding="utf-8"))["fichiers"]
    pivot["etat"].pop("assemble_le")
    return {
        **{nom: (export / donnees_du_cours[k]["nom"]).read_text(encoding="utf-8") for k, nom in MARKDOWN.items()},
        "controle.txt": controle,
        "document.html": re.sub(r"PDF créé le [^,<]+", "PDF créé le <date>", html),
        "pivot.json": json.dumps(pivot, ensure_ascii=False, indent=1),
        "ecoute.json": json.dumps(donnees(cours), ensure_ascii=False, indent=1),
    }


def donner_niveau(copie):
    """Celui que la migration donnera à un cours déjà rédigé, d'avant les niveaux. À retirer avec elle."""
    fiche = copie / "travail" / "infos.json"
    infos = lire_json(fiche)
    ecrire_json(fiche, {"niveau": 3 if infos.get("ecoute_humaine") else 1, **infos})


def ecrire(dossiers, sortie):
    for dossier in dossiers:
        cible = sortie / dossier.name
        cible.mkdir(parents=True)  # déjà là : refuser, pour ne pas écraser une référence
        with tempfile.TemporaryDirectory() as tmp:
            copie = shutil.copytree(dossier, Path(tmp) / "cours")
            donner_niveau(copie)
            for nom, texte in produits(copie, Path(tmp) / "export").items():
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
