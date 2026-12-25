"""Tests de la livraison : une copie du dossier d'export, ou du PDF seul, ailleurs."""

from banc import AvecExport
from dossier_du_cours.fiche_du_cours import completer
from phase3.dossier.nommer_fichiers_export import TYPES, nom_fichier
from socle.fichiers import ecrire_json, lire_json


class Livraison(AvecExport):
    def avec_pdf(self, d):
        """Le PDF tel que 7-creer-pdf.py l'aurait laissé."""
        export, _ = self.exporter(d)
        (donnees,) = export.glob(f"* - {TYPES['donnees'][0]}.json")
        prefixe = donnees.name.removesuffix(f" - {TYPES['donnees'][0]}.json")
        lu = lire_json(donnees)
        nom = nom_fichier(prefixe, "pdf", ".pdf", provisoire=lu["etat"]["version"] == "provisoire")
        (export / nom).write_bytes(b"pdf")
        lu["fichiers"]["pdf"] = {"nom": nom, "protege": False}
        ecrire_json(donnees, lu)

    def test_une_copie_sans_audio_sauf_complete(self):
        d = self.cours(type="CM", numero="4")
        self.avec_pdf(d)
        cle = self.tmp / "clé"
        livre, _ = self.exporter(d, cle)
        self.assertEqual(livre, (cle / "CM 4").resolve())
        noms = sorted(f.name.partition(" - ")[2] for f in livre.iterdir())
        cles = ("texte", "corrections", "donnees", "pdf", "resume", "transcription")
        self.assertEqual([n.rpartition(".")[0] for n in noms], sorted(TYPES[c][0] for c in cles))
        self.exporter(d, cle, "--complet")
        (audio,) = livre.glob("* - Audio du cours.m4a")
        # Une copie, jamais un lien : la modifier ne touche pas au cours.
        self.assertFalse(audio.samefile(d / "sources" / "audio.m4a"))

    def test_le_numero_change_l_ancienne_copie_aussi(self):
        d, cle = self.cours(type="CM", numero="4"), self.tmp / "clé"
        self.avec_pdf(d)
        self.exporter(d, cle)
        self.exporter(d, cle, "--pdf-seul")
        (cle / "à moi.pdf").write_bytes(b"x")
        completer(d, {"numero": "5"})
        self.pivot(d)
        self.avec_pdf(d)
        self.exporter(d, cle)
        self.exporter(d, cle, "--pdf-seul")
        self.assertEqual(
            {f.name for f in cle.iterdir()}, {"CM 5", "à moi.pdf", "CM 5 Cours d'essai - PDF transcrit.pdf"}
        )
        self.assertTrue(all(f.name.startswith("CM 5 ") for f in (cle / "CM 5").iterdir()))

    def test_deux_cours_de_meme_nom_au_meme_endroit_le_second_est_refuse(self):
        un, deux = (self.cours(id=f"essai:{n}", type="CM", numero="4") for n in (1, 2))
        cle = self.tmp / "clé"
        for d in (un, deux):
            self.avec_pdf(d)
        for options in ((), ("--pdf-seul",)):
            livre, _ = self.exporter(un, cle, *options)
            avant = livre.stat().st_mtime_ns
            with self.assertRaises(SystemExit) as e:
                self.exporter(deux, cle, *options)
            self.assertIn("existe déjà, pas pour ce cours", str(e.exception))
            self.assertEqual(livre.stat().st_mtime_ns, avant)

    def test_refus_avant_toute_copie(self):
        d, cle = self.cours(exports={"racine": str(self.tmp / "Exports"), "pdf": "oui"}), self.tmp / "clé"
        with self.assertRaises(SystemExit) as e:  # le PDF voulu n'est pas fait
            self.exporter(d, cle)
        self.assertIn("pas encore produit", str(e.exception))
        self.avec_pdf(d)
        ecrire_json(d / "travail" / "ecoute.json", {"notes": {"1": "x"}})
        with self.assertRaises(SystemExit) as e:  # ce que la personne a écrit n'est pas dans le texte
            self.exporter(d, cle)
        self.assertIn("reprendre", str(e.exception))
        self.pivot(d)
        self.avec_pdf(d)
        with self.assertRaises(SystemExit) as e:  # la personne veut la version finale
            self.exporter(d, cle, "--definitif")
        self.assertIn("retours de la page d'écoute pas reportés", str(e.exception))
        self.assertFalse(cle.exists())
        livre, _ = self.exporter(d, cle)  # provisoire : son nom le dit
        self.assertEqual(len(list(livre.glob("*(provisoire)*"))), 4)

    def test_le_definitif_remplace_le_provisoire(self):
        d, cle = self.cours(), self.tmp / "clé"
        for attente, fin in (({"1": "x"}, " (provisoire)"), ({}, "")):
            ecrire_json(d / "travail" / "ecoute.json", {"notes": attente})
            self.pivot(d)
            self.avec_pdf(d)
            for options in ((), ("--pdf-seul",)):
                self.exporter(d, cle, *options)
            for dossier in (cle, cle / "Cours d'essai", self.exporter(d)[0]):
                pdfs = [f.name for f in dossier.glob("*.pdf")]
                self.assertEqual(pdfs, [f"Cours d'essai - PDF transcrit{fin}.pdf"], dossier)
                self.assertEqual(len(list(dossier.glob("*(provisoire).md"))), 3 if fin and dossier != cle else 0)
