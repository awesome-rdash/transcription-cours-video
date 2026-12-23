"""Tests de la rédaction : contrôles des lots rédigés."""

import json
from importlib import import_module

from banc import AvecTexte, muet
from cours.dossier import Cours

# Un nom qui commence par un chiffre ne s'importe pas avec « import ».
redaction = import_module("redaction")
decoupage = import_module("4-decouper-en-lots")


class Controles(AvecTexte):
    def test_controle_voit_une_dose_inventee_et_une_diapo_oubliee(self):
        ok, sortie = muet(redaction.controler, Cours(self.preparer("{{diapo 1}}\n\nOn donne 50 mg.")))
        self.assertFalse(ok)
        self.assertIn("manquantes [2]", sortie)
        self.assertIn("nombres absents de la source : ['50']", sortie)
        self.assertIn("non repris : ['5']", sortie)

    def test_controle_accepte_un_texte_fidele(self):
        doute = json.dumps({"t": 30, "type": "doute", "sujet": "terme", "origine": "la suite"}) + "\n"
        d = self.preparer(
            "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}\n\n🗣 Suite [⚠ à vérifier, 00:30].",
            doute,
        )
        ok, sortie = muet(redaction.controler, Cours(d))
        self.assertTrue(ok, sortie)
        self.assertIn("À REGARDER : 0", sortie)

    def test_un_lot_redige_n_est_jamais_ecrase(self):
        d = self.preparer("{{diapo 1}} {{diapo 2}}")
        with self.assertRaises(SystemExit):
            muet(decoupage.ecrire_lots, Cours(d), 100)

    def test_paragraphes_trop_longs_signales(self):
        long = "mot " * 61
        self.assertEqual(redaction.controler_longueurs("court\n\n- " + "a " * 40 + "\n    - " + "b " * 40), [])
        self.assertIn("1 paragraphe(s)", redaction.controler_longueurs(f"court\n\n{long}")[0])

    def test_nom_et_page_du_support_ne_sont_pas_des_nombres_du_cours(self):
        source = "## diapo 1 · 00:00 · Dose\nsupport : cours-2024.pdf, page 37\n[00:00] On donne 5 mg."
        self.assertEqual(redaction.controler_nombres("5 mg.", source, [], []), [])

    def test_marque_orale_sur_un_texte_affiche(self):
        fiche = [{"n": 1, "texte": "Effets indésirables :\nhypotension\nToux sèche"}, {"n": 2, "texte": None}]
        texte = (
            "{{diapo 1}}\n\nEffets :\n\n- 🗣 Hypotension\n- 🗣 Toux sèche, surtout nocturne et tenace\n\n"
            "🗣 **À savoir** : effets indésirables.\n\n{{diapo 2}}\n\n🗣 Hypotension."
        )
        problemes = redaction.controler_oral(texte, fiche)
        self.assertEqual(len(problemes), 1)
        self.assertIn("diapo 1", problemes[0])
        self.assertIn("Hypotension", problemes[0])
