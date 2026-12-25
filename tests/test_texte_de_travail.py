"""Tests du texte de travail : à quelle diapo va chaque passage."""

import unittest

from banc import seg
from phase2a.lots.decouper_en_lots import en_lots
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
