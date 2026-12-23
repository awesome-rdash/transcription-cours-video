"""Tests du dépôt : fins de ligne, chemins de machine, versions, documentation à jour."""

import json
import re
import sys
import unittest
from importlib import import_module
from pathlib import Path
from unittest import mock

from banc import RACINE, SKILL


class Depot(unittest.TestCase):
    FICHIERS = [
        f
        for f in RACINE.rglob("*")
        if f.is_file()
        and f.suffix in {".md", ".py", ".json", ".ps1", ".txt", ".toml", ".css", ".svg", ".html", ".js"}
        and not {".git", "essais"} & set(f.relative_to(RACINE).parts)
    ]

    def test_aucun_chemin_de_machine_et_fins_de_ligne_lf(self):
        for f in self.FICHIERS:
            contenu = f.read_bytes()
            self.assertNotIn(b"\r\n", contenu, f)
            self.assertIsNone(
                re.search(rb"[A-Z]:[\\/]+(Users|Git)[\\/]|/c/(Users|Git)/", contenu)
                if f != Path(__file__).resolve()
                else None,
                f,
            )

    def test_versions_egales(self):
        plugin = json.loads((RACINE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["version"], json.loads((SKILL / "credits.json").read_text(encoding="utf-8"))["version"])

    def test_documentation_a_jour(self):
        with mock.patch.object(sys, "path", [str(RACINE / "docs"), *sys.path]):
            generer = import_module("generer")
        # assertTrue : une page entière dans le message d'erreur serait illisible.
        self.assertTrue(generer.page() == generer.PAGE.read_text(encoding="utf-8"), "relancer docs/generer.py")
