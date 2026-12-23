"""Tests du socle : les fichiers de travail."""

from banc import AvecDossier
from socle.fichiers import lire_jsonl


class Fichiers(AvecDossier):
    def test_ligne_invalide_au_milieu_signalee(self):
        f = self.tmp / "x.jsonl"
        f.write_text('{"a": 1}\n{"b"\n{"c": 3}\n', encoding="utf-8")
        with self.assertRaises(ValueError):
            lire_jsonl(f)
