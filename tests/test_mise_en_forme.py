"""Tests de la mise en forme : les noms des personnes."""

import unittest

import banc  # noqa: F401  (le chemin des scripts)
from mise_en_forme.personnes_du_cours import intervenants, noms, personnes


class Personnes(unittest.TestCase):
    def test_plusieurs_personnes_avec_leur_statut(self):
        duo = [{"nom": "Paul Durand", "statut": "Dr"}, {"nom": "Léa Petit", "statut": "IDE"}, {"nom": "A"}]
        self.assertEqual(noms(intervenants({"intervenants": duo})), "Dr Paul Durand, Léa Petit (IDE), A")

    def test_personne(self):
        for vide in (None, [], [{"nom": ""}]):
            self.assertEqual(personnes(vide), [], vide)
