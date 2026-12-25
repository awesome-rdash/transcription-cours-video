"""Tests des sources d'un cours : fichiers reçus gardés tels quels, horodatages d'un extrait."""

import errno
import unittest
from pathlib import Path
from unittest import mock

from banc import AvecTexte, muet
from dossier_du_cours.chemins_du_cours import Chemins
from phase1.recuperation.extraire_texte_documents import lire_documents
from socle.fichiers_de_donnees import ecrire, lire_json
from sources_du_cours import garder_fichier_origine
from sources_du_cours.garder_fichier_origine import garder_document, garder_original, garder_support
from sources_du_cours.recadrer_horodatages import recadrer, recadrer_segments


class Garder(AvecTexte):
    def fichier(self, chemin, contenu):
        ecrire(self.tmp / chemin, contenu)
        return self.tmp / chemin

    def test_un_lien_ou_une_copie_sur_un_autre_disque(self):
        recu, d = self.fichier("recu/a.pdf", "un"), self.tmp / "sources"
        self.assertTrue(garder_original(recu, d).samefile(recu))
        with mock.patch.object(garder_fichier_origine, "lier", return_value=False):
            copie = garder_original(self.fichier("recu/b.pdf", "deux"), d)
        self.assertEqual(copie.read_bytes(), b"deux")
        self.assertFalse(copie.samefile(self.tmp / "recu" / "b.pdf"))

    def test_deux_fichiers_du_meme_nom_sont_gardes_tous_les_deux(self):
        d = self.tmp / "sources"
        for dossier, contenu in (("x", "un"), ("y", "deux"), ("z", "trois"), ("t", "deux")):
            garder_original(self.fichier(f"{dossier}/a.pdf", contenu), d)
        lus = {f.name: f.read_text(encoding="utf-8") for f in d.iterdir()}
        self.assertEqual(lus, {"a.pdf": "un", "a (2).pdf": "deux", "a (3).pdf": "trois"})

    def test_un_chemin_impossible_se_dit_et_n_arrete_rien(self):
        trop_long = OSError(errno.ENOENT, "chemin trop long")
        c = Chemins(self.creer())
        with mock.patch.object(garder_fichier_origine, "lier", side_effect=trop_long):
            nom, sortie = muet(garder_support, c, self.fichier("recu/a.pdf", "un"))
        self.assertEqual(nom, "a.pdf")  # les diapos citent quand même le support
        self.assertIn("a.pdf : chemin trop long", sortie)

    def test_un_support_lu_aussi_comme_document_n_est_garde_qu_une_fois(self):
        c, recu = Chemins(self.creer()), self.fichier("recu/a.pdf", "un")
        garder_document(c, recu)
        garder_support(c, recu)
        garder_document(c, recu)
        self.assertEqual([f.name for f in c.support.iterdir()], ["a.pdf"])
        self.assertEqual(list(c.documents.iterdir()), [])
        self.assertEqual(recu.read_text(encoding="utf-8"), "un")

    def test_une_presentation_convertie_le_pdf_est_le_support(self):
        c, pptx = Chemins(self.creer()), self.fichier("recu/cours.pptx", "diapos")
        for conversion in ("un pdf", "le même, à une autre heure"):
            self.assertEqual(garder_support(c, self.fichier("tmp/cours.pdf", conversion), original=pptx), "cours.pdf")
        self.assertEqual([f.read_text(encoding="utf-8") for f in c.support.iterdir()], ["un pdf"])
        self.assertEqual([f.name for f in c.documents.iterdir()], ["cours.pptx"])

    def test_le_pivot_liste_les_entrees(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}\n\nSuite.")
        muet(lire_documents, d, [self.fichier("recu/consignes.txt", "à lire")])
        garder_support(Chemins(d), self.fichier("recu/diapos.pdf", "x"))
        ecrire(d / "sources" / "sous-titres-origine.vtt", "WEBVTT")
        self.pivot(d)
        fichiers = lire_json(d / "pivot.json")["fichiers"]
        attendus = {
            "support": ["sources/support/diapos.pdf"],
            "documents": ["sources/documents/consignes.txt"],
            "sous_titres": ["sources/sous-titres-origine.vtt"],
            "texte_des_documents": "sources/ressource.md",
        }
        self.assertEqual({k: fichiers.get(k) for k in attendus}, attendus)
        self.assertIn("consignes.txt, page 1", Path(d / fichiers["texte_des_documents"]).read_text(encoding="utf-8"))


class Extrait(unittest.TestCase):
    def test_horodatages_d_un_extrait(self):
        d = [{"t": t} for t in (0, 50, 130, 200, 700)]
        self.assertEqual([x["t"] for x in recadrer(d, 100, 300)], [0, 30, 100])
        self.assertEqual(recadrer(d), d)

    def test_segments_d_un_extrait(self):
        s = [[0, 213, 1000], [1000, 1300, 4000]]
        self.assertEqual(recadrer_segments(s), (0, None, s))
        self.assertEqual(recadrer_segments(s, 900, 200), (1112, 288, [[0, 1, 100], [100, 188, 200]]))
        self.assertIsNone(recadrer_segments(s, 5000, 10))
