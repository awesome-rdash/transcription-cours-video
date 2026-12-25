"""Tests des diapos que le PDF et le fichier des cartes montrent, et de leur titre."""

import unittest

import banc  # noqa: F401
from phase3.diapos_exportees.choisir_diapos_exportees import diapos_exportees
from phase3.diapos_exportees.titrer_diapo_exportee import plusieurs_supports, titre_dans_le_pdf, titre_dans_les_cartes


def diapo(n, texte="un", parties=(), points=(), support=None, titre="Dose", image="images/1.png", debut=60):
    return {
        **{"n": n, "texte": texte, "parties": list(parties), "points": list(points), "support": support},
        **{"titre": titre, "image": image, "debut": debut},
    }


def page(numero, sure=True, fichier="s.pdf"):
    return {"fichier": fichier, "page": numero, "pris": "page" if sure else "capture", "page_sure": sure}


class Choix(unittest.TestCase):
    def test_une_diapo_muette_part_et_son_titre_de_partie_reste(self):
        ouvert, tranche = {"etat": "ouvert", "t": 5}, {"etat": "tranché", "t": 5}
        diapos = [
            diapo(1, parties=["1. A"]),
            diapo(2, "", parties=["2. B"], points=[tranche]),
            diapo(3, "", parties=["3. C"]),
            diapo(4),
            diapo(5, "", points=[ouvert]),
            diapo(6, ""),
        ]
        rendues = [(d["n"], d["parties"]) for d in diapos_exportees(diapos)]
        self.assertEqual(rendues, [(1, ["1. A"]), (4, ["2. B", "3. C"]), (5, [])])
        self.assertEqual(diapos[3]["parties"], [])  # les données du cours ne changent pas


class Titres(unittest.TestCase):
    def test_la_page_seulement_si_elle_est_sure(self):
        for d, pdf, cartes in (
            (diapo(9, support=page(12)), "Diapo 9, support p. 12 : Dose (01:00)", "Diapo 9 (01:00) : Dose"),
            (diapo(9, support=page(12, sure=False)), "Diapo 9 : Dose (01:00)", "Diapo 9 (01:00) : Dose"),
            (diapo(9, titre=None), "Diapo 9 (01:00)", "Diapo 9 (01:00)"),
            (diapo(2, titre="Partie 2", image=None, debut=600), "Passage 2 (10:00)", "Partie 2 (10:00)"),
        ):
            with self.subTest(pdf):
                self.assertEqual((titre_dans_le_pdf(d, False), titre_dans_les_cartes(d)), (pdf, cartes))

    def test_deux_supports_le_nom_du_fichier_accompagne_la_page(self):
        diapos = [diapo(1, support=page(3, fichier="a.pdf")), diapo(2, support=page(3, fichier="b.pdf"))]
        self.assertTrue(plusieurs_supports({"diapos": diapos, "fichiers": {}}))
        self.assertFalse(plusieurs_supports({"diapos": diapos[:1], "fichiers": {"support": ["sources/support/a.pdf"]}}))
        self.assertTrue(plusieurs_supports({"diapos": diapos[:1], "fichiers": {"support": ["x/a.pdf", "x/c.pdf"]}}))
        self.assertEqual(titre_dans_le_pdf(diapos[0], True), "Diapo 1, a.pdf p. 3 : Dose (01:00)")
