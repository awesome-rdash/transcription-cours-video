"""Tests du texte de travail : à quelle diapo va chaque passage, la durée du cours."""

import unittest
from types import SimpleNamespace

from banc import seg
from phase2a.lots.decouper_en_lots import en_lots
from texte_de_travail.calculer_duree_du_cours import duree_du_cours
from texte_de_travail.passages_par_diapo import decouper


class Decoupage(unittest.TestCase):
    D = [
        {"n": 1, "debut": 5, "titre": "A"},
        {"n": 2, "debut": 30, "titre": "B"},
        {"n": 3, "debut": 31, "titre": "C"},
        {"n": 4, "debut": 60, "titre": "D"},
    ]

    def test_chaque_passage_va_a_la_diapo_affichee_en_son_milieu(self):
        p = decouper([seg(0, 4), seg(6, 29), seg(28, 40), seg(58, 61), seg(59, 65)], self.D)
        self.assertEqual([len(s) for _, s in p], [2, 0, 2, 1])

    def test_aucun_passage_perdu_ni_double(self):
        segments = [seg(i, i + 1.5, f"m{i}") for i in range(0, 90)]
        p = decouper(segments, self.D)
        self.assertEqual([s for _, ss in p for s in ss], segments)
        lots = en_lots(p, 20)
        self.assertEqual([x for lot in lots for x in lot], p)

    def test_sans_diapo_des_parties_de_dix_minutes(self):
        p = decouper([seg(0, 10), seg(700, 710), seg(1300, 1310)], [])
        self.assertEqual([d["debut"] for d, _ in p], [0, 600, 1200])
        self.assertEqual([len(s) for _, s in p], [1, 1, 1])


class Duree(unittest.TestCase):
    def duree(self, *segments):
        return duree_du_cours(SimpleNamespace(segments=segments, infos={"duree": 6000}))

    def test_sans_les_blancs_ni_les_mots_isoles_autour(self):
        long = "mot " * 100
        self.assertEqual(self.duree(seg(1, 3), seg(450, 900, long), seg(1500, 2000, long), seg(2100, 2102)), 1550)

    def test_enregistrement_presque_muet(self):
        self.assertEqual(self.duree(seg(10, 12), seg(100, 110)), 100)

    def test_avant_la_transcription_celle_de_l_enregistrement(self):
        self.assertEqual(self.duree(), 6000)
