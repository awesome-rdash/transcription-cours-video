"""Tests du socle : les fichiers de travail, les horodatages."""

import unittest

from banc import AvecDossier
from socle.fichiers_de_donnees import lire_jsonl
from socle.horodatages_affiches import en_secondes


class Fichiers(AvecDossier):
    def test_ligne_invalide_au_milieu_signalee(self):
        f = self.tmp / "x.jsonl"
        f.write_text('{"a": 1}\n{"b"\n{"c": 3}\n', encoding="utf-8")
        with self.assertRaises(ValueError):
            lire_jsonl(f)


class Horodatages(unittest.TestCase):
    def test_moment_ecrit_en_secondes(self):
        self.assertEqual([en_secondes(m) for m in ("32:34", " 1:02:12")], [1954, 3732])
