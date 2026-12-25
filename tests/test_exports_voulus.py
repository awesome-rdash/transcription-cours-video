"""Tests d'exports.json, ce que la personne veut en sortie, et de la place du cours dans son périmètre."""

from banc import AvecDossier, AvecExport, muet
from cours.creation import completer
from dossier_du_cours.arborescence_du_cours import SANS_REGLE, place_du_cours
from dossier_du_cours.exports_voulus import lire_exports, noter_exports, racine_des_exports, reponses_a_reprendre
from socle.chemins import MAISON
from socle.fichiers import ecrire_json, lire_json


class Voulus(AvecDossier):
    def test_les_reponses_ne_restent_pas_dans_les_informations(self):
        d = self.creer(exports={"pdf": "oui", "racine": "R"})
        self.assertNotIn("exports", lire_json(d / "travail" / "infos.json"))
        noter_exports(d, dossier="R/IFSI", livraisons=["L"])
        completer(d, {"exports": {"pdf": None}, "numero": "4"})
        voulus = {"pdf": None, "racine": "R", "dossier": "R/IFSI", "livraisons": ["L"]}
        self.assertEqual(lire_exports(d), voulus)
        # Un cours tiré d'une vidéo reprend les choix, pas l'endroit.
        self.assertEqual(reponses_a_reprendre(d), {"pdf": None, "racine": "R"})

    def test_un_ancien_cours_garde_ses_reponses(self):
        d = self.creer(pdf=True, livres=["L"])
        self.assertEqual(lire_exports(d), {"pdf": "oui", "livraisons": ["L"]})
        noter_exports(d, racine="R")
        self.assertEqual(lire_json(d / "exports.json"), {"pdf": "oui", "livraisons": ["L"], "racine": "R"})


class Perimetre(AvecDossier):
    def regler(self, *regles):
        ecrire_json(MAISON / "reglages.json", {"emplacements": list(regles)})
        self.addCleanup((MAISON / "reglages.json").unlink, missing_ok=True)

    def test_la_racine_n_est_jamais_devinee(self):
        with self.assertRaises(SystemExit) as e:
            racine_des_exports({}, {"perimetre": None})
        self.assertIn("demander à la personne", str(e.exception))
        self.regler({"perimetre": "IFSI", "exports": "A"}, {"perimetre": "PSE", "exports": "B"})
        self.assertEqual(racine_des_exports({}, {"perimetre": "PSE"}), "B")
        self.assertEqual(racine_des_exports({"racine": "C"}, {"perimetre": "PSE"}), "C")
        with self.assertRaises(SystemExit):  # deux règles : on ne choisit pas pour la personne
            racine_des_exports({}, {"perimetre": None})

    def test_un_cours_sans_perimetre_prend_la_seule_regle(self):
        infos = {"titre": "T", "semestre": "3"}
        self.assertEqual(place_du_cours(infos), {"perimetre": None, "arborescence": [{"court": "T", "long": "T"}]})
        regle = {"perimetre": "IFSI", "arborescence": [{"court": "S{semestre}"}, *SANS_REGLE]}
        self.regler(regle)
        place = {"perimetre": "IFSI", "arborescence": [{"court": "S3", "long": "S3"}, {"court": "T", "long": "T"}]}
        self.assertEqual(place_du_cours(infos), place)
        self.regler(regle, {"perimetre": "PSE"})
        self.assertIsNone(place_du_cours(infos)["perimetre"])


class Relance(AvecExport):
    def test_completer_dit_que_le_pivot_ne_dit_plus_la_meme_chose(self):
        d = self.preparer(self.REDIGE)
        self.assertFalse(muet(completer, d, {"numero": "4"})[0])
        self.pivot(d)
        self.assertTrue(muet(completer, d, {"numero": "5"})[0])
        self.assertFalse(muet(completer, d, {"exports": {"pdf": "oui"}})[0])  # le pivot n'en sait rien
