"""Où est chaque fichier d'un cours. Seul module qui connaît ces chemins : les autres les lui demandent."""

from pathlib import Path

from socle.console_du_script import erreur


class Chemins:
    """Le rangement décrit dans references/formats/dossier-du-cours.md. Rien ne dit qu'un fichier existe."""

    def __init__(self, dossier):
        d = self.dossier = Path(dossier)
        self.fiche, self.exports, self.pivot = d / "fiche.json", d / "exports.json", d / "pivot.json"
        self.transcription_brute, self.images = d / "transcription-brute.md", d / "images"
        self.journal_de_migration = d / "migration.json"

        s = self.sources = d / "sources"
        self.diapos, self.horodatages = s / "diapos.json", s / "horodatages.json"
        self.ressource, self.sous_titres = s / "ressource.md", s / "sous-titres.jsonl"
        self.support, self.documents = s / "support", s / "documents"
        self.captures, self.pages = s / "captures", s / "pages"

        t = self.travail = d / "travail"
        self.transcription, self.segments = t / "transcription.json", t / "segments.jsonl"
        self.lots, self.sources_consultees = t / "lots", t / "sources-consultees.json"
        self.heures = t / "heures"
        self.ecoute, self.retours = t / "ecoute.json", t / "retours.md"

    def audios(self):
        return sorted(self.sources.glob("audio.*"))

    def videos(self):
        return [f for motif in ("video.*", "video-*.*") for f in sorted(self.sources.glob(motif))]

    def sous_titres_origine(self):
        return sorted(self.sources.glob("sous-titres-origine*"))

    def relatif(self, chemin):
        """Tel qu'il s'écrit dans diapos.json et pivot.json : depuis le dossier du cours, avec des « / »."""
        return chemin.relative_to(self.dossier).as_posix()


def chemins_du_cours(dossier):
    """Refuse un cours pas encore migré, ou à moitié : fiche.json est la dernière chose que la migration écrit."""
    c = Chemins(dossier)
    if not c.fiche.exists():
        if c.journal_de_migration.exists():
            erreur(f"migration coupée : {dossier}. La relancer sur ce cours, par « appliquer » ou « annuler ».")
        if (c.travail / "infos.json").exists():
            erreur(f"ancien rangement : {dossier}. Lancer la migration des cours, « simuler » puis « appliquer ».")
    return c
