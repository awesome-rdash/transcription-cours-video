"""Tests de la mise en forme : les noms des personnes, les parties manquantes."""

import unittest

import banc  # noqa: F401  (le chemin des scripts)
from mise_en_forme.parties_manquantes import manques
from mise_en_forme.personnes_du_cours import intervenants, noms, personnes


class Personnes(unittest.TestCase):
    def test_plusieurs_personnes_avec_leur_statut(self):
        duo = [{"nom": "Paul Durand", "statut": "Dr"}, {"nom": "Léa Petit", "statut": "IDE"}, {"nom": "A"}]
        self.assertEqual(noms(intervenants({"intervenants": duo})), "Dr Paul Durand, Léa Petit (IDE), A")

    def test_personne(self):
        for vide in (None, [], [{"nom": ""}]):
            self.assertEqual(personnes(vide), [], vide)


class Manques(unittest.TestCase):
    def test_question_ou_mot_inaudible_sans_les_heures(self):
        coupure = "L'enregistrement s'arrête à 05:00, pendant la diapo 6"
        for note, voulue in (
            ("18:39 : un mot de la patiente non compris.", "Un mot de la patiente non compris"),
            ("Questions de la salle inaudibles : 17:04, 34:46, 1:01:43.", "Questions de la salle inaudibles"),
            ("Questions non audibles (vers 42:01-42:17 et 47:06)", "Questions non audibles"),
            ("Deux questions inaudibles, vers 39:35 et 40:40 ; lues.", "Deux questions inaudibles ; lues"),
            (coupure, coupure),
        ):
            self.assertEqual(manques({"manques": [note]}), voulue)
        self.assertEqual(manques({"manques": ["début coupé", "00:30 inaudible"]}), "début coupé ; 00:30 inaudible")
        self.assertEqual(manques({"manques": "ancien texte"}), "ancien texte")
        self.assertEqual(manques({}), "")
