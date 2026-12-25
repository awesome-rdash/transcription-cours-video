"""Tests des sources : ce qu'elles disent d'un point, et la liste de celles qui ont été consultées."""

import json

from banc import AvecTexte, muet
from phase3.markdown.ecrire_fichiers_markdown import fichiers_markdown
from redaction.controles.ensemble import controler
from socle.fichiers import ecrire_json
from texte_de_travail.contenu_du_cours import Cours

REDIGE = "{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}"


class Apport(AvecTexte):
    def cours(self, *sources):
        point = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral", "ecart_source": False}
        point |= {"justification": "La diapo dit 10 mg.", "sources": list(sources)}
        return self.preparer(REDIGE, json.dumps(point) + "\n", id=f"essai:{len(str(sources))}")

    def test_un_titre_et_un_apport_court(self):
        for source, attendu in (
            ({"titre": "HAS, 2023", "apport": "a" * 400}, None),
            ({"titre": "HAS, 2023"}, None),  # cours fait avant ce champ
            ({"titre": "HAS, 2023", "apport": "a" * 401}, "« apport » de 401 caractères"),
            ({"apport": "10 mg"}, "source sans « titre »"),
        ):
            with self.subTest(source=source):
                ok, sortie = muet(controler, Cours(self.cours(source)))
                self.assertEqual(ok, attendu is None, sortie)
                self.assertIn(attendu or "À CORRIGER : 0", sortie)

    def test_du_pivot_aux_corrections(self):
        une = {"titre": "HAS, 2023", "page": "p. 12", "apport": "la dose est **10 mg**."}
        pivot = self.pivot(self.cours(une, {"titre": "Collège, 2022"}))
        self.assertNotIn("complements", pivot)
        points = [p for d in pivot["diapos"] for p in d["points"]] + pivot["corrections"]
        self.assertEqual([p["sources"] for p in points], [[une, {"titre": "Collège, 2022"}]] * len(points))
        self.assertTrue(points)
        ecrit = fichiers_markdown(pivot)["corrections"]
        self.assertIn("La diapo dit 10 mg.", ecrit)
        self.assertIn("HAS, 2023, p. 12 : la dose est **10 mg**", ecrit)


class Consultees(AvecTexte):
    BONNE = {"titre": "HAS, 2023", "origine": "liste du sujet", "points_cherches": 2, "points_trouves": 0}

    def test_une_liste_fausse_se_corrige_avant_l_assemblage(self):
        d = self.preparer(REDIGE)
        for liste, attendu in (
            ([], None),
            ([self.BONNE, {**self.BONNE, "origine": "réglages", "points_trouves": 2}], None),
            ({"HAS": 2}, "une liste d'objets"),
            ([{**self.BONNE, "titre": ""}], "source 1 : « titre »"),
            ([self.BONNE, {**self.BONNE, "titre": "D:/Livres/cardio.pdf"}], "source 2 : « titre »"),
            ([{**self.BONNE, "origine": "internet"}], "« origine » à choisir"),
            ([{**self.BONNE, "points_trouves": 3}], "« points_trouves » entre 0"),
            ([{**self.BONNE, "points_cherches": 0}], "« points_trouves » entre 0"),
            ([{**self.BONNE, "points_cherches": "2"}], "« points_trouves » entre 0"),
        ):
            with self.subTest(liste=liste):
                ecrire_json(d / "travail" / "sources-consultees.json", liste)
                ok, sortie = muet(controler, Cours(d))
                self.assertEqual(ok, attendu is None, sortie)
                self.assertIn(attendu or "À CORRIGER : 0", sortie)

    def test_le_pivot_distingue_pas_note_et_aucune(self):
        d = self.preparer(REDIGE)
        self.assertNotIn("sources_consultees", self.pivot(d)["verification"])
        for liste in ([], [self.BONNE]):
            ecrire_json(d / "travail" / "sources-consultees.json", liste)
            self.assertEqual(self.pivot(d)["verification"]["sources_consultees"], liste)
