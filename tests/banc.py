"""Banc d'essai des tests : le chemin des scripts, un dossier durable jetable, un cours d'essai.

À importer avant tout module du skill : c'est lui qui ouvre le chemin des scripts.
"""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from importlib import import_module
from pathlib import Path
from unittest import mock

RACINE = Path(__file__).resolve().parent.parent
SKILL = RACINE / "skills" / "transcription-cours-video"
MAISON = tempfile.TemporaryDirectory()
os.environ["TRANSCRIPTION_COURS_MAISON"] = MAISON.name
sys.path.insert(0, str(SKILL / "scripts"))

from cours import creation, registre  # noqa: E402
from cours.dossier import Cours  # noqa: E402
from pdf.document import composer  # noqa: E402
from pivot_du_cours.lire_pivot import lire_pivot  # noqa: E402
from pivot_du_cours.refuser_document_incomplet import refuser_points_ouverts, refuser_retours_en_attente  # noqa: E402
from redaction.assemblage import assembler  # noqa: E402
from redaction.lots import ecrire_lots  # noqa: E402
from socle.fichiers import ecrire, ecrire_json  # noqa: E402


def seg(debut, fin, texte="mot"):
    return {"debut": debut, "fin": fin, "texte": texte}


def muet(f, *a, **k):
    sortie = io.StringIO()
    with redirect_stdout(sortie):
        r = f(*a, **k)
    return r, sortie.getvalue()


class AvecDossier(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        registre.REGISTRE.unlink(missing_ok=True)

    def creer(self, **infos):
        return creation.creer(self.tmp, {"titre": "Cours d'essai", "id": "essai:1", **infos})[0]


class AvecTexte(AvecDossier):
    def preparer(self, redige, corrections="", **infos):
        d = self.creer(**{"relecture_modele": "Opus", "contenu_verifie": True, **infos})
        t = d / "travail"
        ecrire(
            t / "segments.jsonl",
            "".join(
                json.dumps(s) + "\n"
                for s in [seg(0, 9, "On donne 5 mg deux fois."), seg(30, 39, "Attention à la suite.")]
            ),
        )
        ecrire_json(t / "transcription.json", {"etat": "fini", "modele": "faux"})
        ecrire_json(
            t / "diapos.json",
            [
                {"n": 1, "debut": 0, "titre": "Dose", "image": None},
                {"n": 2, "debut": 25, "titre": "Suite", "image": None},
            ],
        )
        muet(ecrire_lots, Cours(d), 1800)
        ecrire(t / "lots" / "01.redige.md", redige)
        ecrire(t / "lots" / "01.resume.md", "## Traitement\n\n- 5 mg\n")
        ecrire(t / "lots" / "01.corrections.jsonl", corrections)
        return d

    def pivot(self, d):
        """Assemble le cours et rend son pivot."""
        muet(assembler, Cours(d))
        return lire_pivot(d / "pivot.json")

    def page(self, d):
        """Le HTML du PDF, avec les refus de l'étape 7, sans navigateur."""
        pivot = self.pivot(d)
        refuser_retours_en_attente(pivot)
        refuser_points_ouverts(pivot)
        return composer(pivot, d)


class AvecExport(AvecTexte):
    """Un cours assemblé, dont les exports vont dans le dossier jetable."""

    REDIGE = "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}\n\n🗣 Suite."

    def cours(self, **infos):
        d = self.preparer(self.REDIGE, **{"exports": {"racine": str(self.tmp / "Exports")}, **infos})
        (d / "travail" / "audio.m4a").write_bytes(b"le son")
        self.pivot(d)
        return d

    def exporter(self, d, *options):
        """Joue 3-exporter-dossier.py ; rend (dossier d'export, ce qu'il affiche)."""
        with mock.patch.object(sys, "argv", ["3-exporter-dossier.py", str(d), *map(str, options)]):
            _, sortie = muet(import_module("3-exporter-dossier").main)
        return Path(sortie.strip().rpartition(" : ")[2]), sortie
