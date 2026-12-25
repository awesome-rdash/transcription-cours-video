"""Le rangement d'avant fiche.json et sources/. Seule la migration le lit : tout le reste le refuse."""

import re
from collections import Counter
from pathlib import Path

from socle.fichiers_de_donnees import lire_json

TRAVAIL = "travail"
FICHE = f"{TRAVAIL}/infos.json"
DIAPOS = f"{TRAVAIL}/diapos.json"
RESSOURCE = f"{TRAVAIL}/ressource.md"
# Ce que la phase 1 écrivait dans travail/, et qui va dans sources/ sous le même nom.
VERS_SOURCES = [
    *("audio.*", "video.*", "video-*.*", "ressource.md", "horodatages.json", "diapos.json"),
    *("captures", "pages", "planche-[0-9]*.png", "support-[0-9]*.png"),
]
RESTENT = {"transcription.json", "segments.jsonl", "lots", "ecoute.json", "retours.md", "sources-consultees.json"}
PRODUITS = ["texte-redige.md", "resume.md", "corrections.md", "fiche-technique.json", "document.pdf"]
A_LA_RACINE = {"travail", "images", "transcription-brute.md", "pivot.json", "exports.json", "document.html", *PRODUITS}


def est_ancien(dossier):
    return (Path(dossier) / FICHE).exists()


def lire_ancienne_fiche(dossier):
    return lire_json(Path(dossier) / FICHE, {})


def a_deplacer(dossier):
    """Les noms de travail/ qui vont dans sources/."""
    travail = Path(dossier) / "travail"
    # Coupé en écrivant, un script d'avant a pu laisser un « .tmp » : ce n'est pas l'audio.
    trouves = {f.name for motif in VERS_SOURCES for f in travail.glob(motif) if f.suffix != ".tmp"}
    return sorted(trouves)


def par_sorte(noms):
    """« relecture-A.md » et « relecture-B.md » : une seule ligne, « relecture-X.md (2) »."""

    def sorte(nom):
        base, suffixe = re.fullmatch(r"(.*?)(\.\w+)?", nom).groups()
        return re.sub(r"\d+", "N", re.sub(r"-[A-Z]$", "-X", base)) + (suffixe or "")

    sortes = Counter(map(sorte, sorted(noms)))
    return ", ".join(f"{sorte} ({n})" if n > 1 else sorte for sorte, n in sortes.items())


def inconnus(dossier):
    """Ce que la migration laisse en place sans savoir ce que c'est."""
    dossier = Path(dossier)
    connus = {*a_deplacer(dossier), *RESTENT, "infos.json"}
    noms = [f"travail/{f.name}" for f in (dossier / "travail").iterdir() if f.name not in connus]
    return noms + [f.name for f in dossier.iterdir() if f.name not in A_LA_RACINE]
