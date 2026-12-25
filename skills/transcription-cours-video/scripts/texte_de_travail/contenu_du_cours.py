"""Un cours et ce que les phases 1 et 2 y ont écrit : fiche, transcription, parties, lots, corrections."""

import re

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.fiche_du_cours import lire_fiche
from socle.fichiers_de_donnees import lire_json, lire_jsonl
from texte_de_travail.joindre_lots import joindre
from texte_de_travail.passages_par_diapo import decouper


class Cours:
    def __init__(self, dossier):
        self.infos = lire_fiche(dossier)
        self.chemins = chemins_du_cours(dossier)
        self.dossier = self.chemins.dossier
        self.transcription = lire_json(self.chemins.transcription, {})
        self.segments = lire_jsonl(self.chemins.segments)
        self.parties = decouper(self.segments, lire_json(self.chemins.diapos, []))
        self.diapos = [d for d, _ in self.parties]
        self.lots = sorted(f for f in self.chemins.lots.glob("*.md") if re.fullmatch(r"\d+", f.stem))

    def morceaux(self, suffixe):
        """NN.redige.md, NN.resume.md ou NN.corrections.jsonl de chaque lot, qu'ils existent ou non."""
        return [f.with_name(f"{f.stem}.{suffixe}") for f in self.lots]

    def corrections(self):
        toutes = [c for f in self.morceaux("corrections.jsonl") for c in lire_jsonl(f)]
        return sorted(toutes, key=lambda c: c["t"])

    def assemble(self, suffixe):
        return joindre(f.read_text(encoding="utf-8-sig") for f in self.morceaux(suffixe))
