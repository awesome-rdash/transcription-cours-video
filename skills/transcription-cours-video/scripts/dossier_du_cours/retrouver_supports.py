"""Retrouver, à côté d'un ancien cours, les fichiers donnés avec lui : leur nom est tout ce qui en a été gardé."""

import re
import unicodedata
from pathlib import Path

from dossier_du_cours.ancien_rangement import DIAPOS, RESSOURCE
from socle.fichiers_de_donnees import lire_json


def meme_nom(nom):
    """Un « é » s'écrit de deux façons selon la machine qui a nommé le fichier."""
    return unicodedata.normalize("NFC", nom)


def noms_cites(dossier):
    """(noms des supports, noms des autres documents)."""
    supports = [(d.get("support") or {}).get("fichier") for d in lire_json(dossier / DIAPOS, [])]
    supports = list(dict.fromkeys(filter(None, supports)))
    texte = dossier / RESSOURCE
    texte = texte.read_text(encoding="utf-8-sig") if texte.exists() else ""
    documents = dict.fromkeys(re.findall(r"^## (.+), page \d+$", texte, re.M))
    return supports, [n for n in documents if n not in supports]


def retrouver(dossier, infos):
    """[(« support » ou « documents », nom, fichier ou None)], et les dossiers où ils ont été cherchés.

    Un seul fichier de ce nom, sinon None : on ne devine pas lequel. Un cours recomposé les a près de ses vidéos.
    """
    dossier = Path(dossier)
    endroits = [dossier.parent, *(Path(e["dossier"]).parent for e in infos.get("extraits") or [] if e.get("dossier"))]
    endroits = [d for d in dict.fromkeys(endroits) if d.is_dir()]
    presents = {}
    for f in (f for d in endroits for f in d.iterdir() if f.is_file()):
        presents.setdefault(meme_nom(f.name), []).append(f)
    trouves = []
    for sorte, noms in zip(("support", "documents"), noms_cites(dossier)):
        for nom in noms:
            candidats = presents.get(meme_nom(nom), [])
            trouves.append((sorte, nom, candidats[0] if len(candidats) == 1 else None))
    return trouves, endroits
