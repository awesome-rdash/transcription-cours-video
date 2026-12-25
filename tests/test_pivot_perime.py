"""Tests de la fraîcheur de pivot.json : ce qui a changé depuis l'assemblage arrête l'export, le reste non."""

import os

from banc import AvecExport
from dossier_du_cours.fiche_du_cours import completer
from dossier_du_cours.refuser_pivot_perime import refuser_pivot_perime
from socle.fichiers import ecrire, ecrire_json, lire_json


class Fraicheur(AvecExport):
    def setUp(self):
        super().setUp()
        self.d = self.cours()

    def vieillir(self):
        """Comme si l'assemblage datait d'hier : une écriture à la même seconde ne dirait rien."""
        for f in (self.d, *self.d.rglob("*")):
            os.utime(f, (1000, 1000))

    def test_un_changement_du_cours_arrete_l_export(self):
        ecoute = self.d / "travail" / "ecoute.json"
        lots, diapos = self.d / "travail" / "lots", self.d / "sources" / "diapos.json"
        for nom, changer in (
            ("01.redige.md", lambda: ecrire(lots / "01.redige.md", self.REDIGE + " Et plus.")),
            ("01.resume.md", lambda: ecrire(lots / "01.resume.md", "- autre\n")),
            ("01.corrections.jsonl", lambda: ecrire(lots / "01.corrections.jsonl", "")),
            ("fiche.json", lambda: completer(self.d, {"titre": "Autre titre"})),
            ("diapos.json", lambda: ecrire_json(diapos, lire_json(diapos))),
            ("sources-consultees.json", lambda: ecrire_json(self.d / "travail" / "sources-consultees.json", [])),
            ("ecoute.json", lambda: ecrire_json(ecoute, {"notes": {"1": "x"}})),
            ("ecoute.json", lambda: ecrire_json(ecoute, {"blocs": {"01:0": {}}})),
            ("ecoute.json", lambda: ecrire_json(ecoute, {"reponses": {"a": "confirmé"}})),
        ):
            with self.subTest(nom):
                self.vieillir()
                refuser_pivot_perime(self.d)
                changer()
                for options in ((), ("--definitif",)):
                    with self.assertRaises(SystemExit) as e:
                        self.exporter(self.d, *options)
                    self.assertIn(f"depuis son assemblage ({nom}) : relancer l'assemblage", str(e.exception))
                ecoute.unlink(missing_ok=True)
        self.pivot(self.d)
        self.exporter(self.d)

    def test_une_ecriture_qui_ne_change_pas_le_document_n_arrete_rien(self):
        travail = self.d / "travail"
        for changer in (
            lambda: ecrire_json(travail / "ecoute.json", {"ecoutees": [1], "position": 30, "blocs": {}, "notes": {}}),
            lambda: completer(self.d, {"exports": {"pdf": "oui"}}),
            lambda: completer(self.d, {"titre": lire_json(self.d / "fiche.json")["titre"]}),
            lambda: ecrire(travail / "retours.md", "x"),
            lambda: ecrire(travail / "lots" / "01.md", "x"),
        ):
            self.vieillir()
            changer()
            refuser_pivot_perime(self.d)
        self.exporter(self.d)

    def test_des_retours_connus_de_l_assemblage_s_exportent_en_provisoire(self):
        ecrire_json(self.d / "travail" / "ecoute.json", {"notes": {"1": "x"}})
        self.pivot(self.d)
        export, _ = self.exporter(self.d)
        self.assertEqual(len(list(export.glob("*(provisoire)*"))), 3)
