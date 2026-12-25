"""Tests du découpage en lots."""

from banc import AvecTexte, muet
from phase2a.lots.decouper_en_lots import ecrire_lots
from texte_de_travail.contenu_du_cours import Cours


class Lots(AvecTexte):
    def test_un_lot_redige_n_est_jamais_ecrase(self):
        d = self.preparer("{{diapo 1}} {{diapo 2}}")
        with self.assertRaises(SystemExit):
            muet(ecrire_lots, Cours(d), 100)
