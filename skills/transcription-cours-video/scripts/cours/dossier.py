"""Le dossier d'un cours et ce que les scripts y ont écrit."""

import re
from pathlib import Path

from cours.lots import joindre
from cours.parties import decouper
from socle.chemins import SKILL
from socle.console import erreur
from socle.fichiers import lire_json, lire_jsonl


def fiche_du_cours(dossier):
    fiche = Path(dossier) / "travail" / "infos.json"
    if not fiche.exists():
        erreur(f"{dossier} n'est pas un dossier de cours.")
    return fiche


def dossier_des_regles(infos):
    """regles/<profil>/, choisi par le champ « profil » des informations du cours."""
    regles, nom = SKILL / "regles", infos.get("profil") or "cours-ifsi"
    connus = sorted(d.name for d in regles.iterdir() if d.is_dir())
    if nom not in connus:
        erreur(f"profil de règles inconnu : « {nom} ». Profils possibles : {', '.join(connus)}.")
    return regles / nom


class Cours:
    """Un dossier de cours et tout ce que les scripts y ont écrit."""

    def __init__(self, dossier):
        self.dossier = Path(dossier)
        self.travail = self.dossier / "travail"
        self.infos = lire_json(self.travail / "infos.json")
        if self.infos is None:
            erreur("indiquer le dossier d'un cours déjà créé, ou créer le cours d'abord.")
        self.transcription = lire_json(self.travail / "transcription.json", {})
        self.segments = lire_jsonl(self.travail / "segments.jsonl")
        self.parties = decouper(self.segments, lire_json(self.travail / "diapos.json", []))
        self.diapos = [d for d, _ in self.parties]
        self.lots = sorted(f for f in (self.travail / "lots").glob("*.md") if re.fullmatch(r"\d+", f.stem))

    def morceaux(self, suffixe):
        """NN.redige.md, NN.resume.md ou NN.corrections.jsonl de chaque lot, qu'ils existent ou non."""
        return [f.with_name(f"{f.stem}.{suffixe}") for f in self.lots]

    def corrections(self):
        toutes = [c for f in self.morceaux("corrections.jsonl") for c in lire_jsonl(f)]
        return sorted(toutes, key=lambda c: c["t"])

    def assemble(self, suffixe):
        return joindre(f.read_text(encoding="utf-8-sig") for f in self.morceaux(suffixe))
