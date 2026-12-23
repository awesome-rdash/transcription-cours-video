"""Tests de la livraison : copie des fichiers finaux, nettoyage, nom du PDF."""

from importlib import import_module

from banc import AvecDossier
from socle.fichiers import ecrire, ecrire_json, lire_json

# Un nom qui commence par un chiffre ne s'importe pas avec « import ».
livraison = import_module("8-livrer-fichiers")


class Livraison(AvecDossier):
    def test_nettoyer_supprime_la_video_et_garde_l_audio(self):
        d = self.creer()
        for n in ("audio.m4a", "video.mkv", "segments.jsonl"):
            (d / "travail" / n).write_text("x", encoding="utf-8")
        self.assertEqual(livraison.nettoyer(d), ["video.mkv"])
        for n in ("audio.m4a", "segments.jsonl"):
            self.assertTrue((d / "travail" / n).exists(), n)

    def test_livrer_copie_les_fichiers_finaux_sans_ecraser_ceux_d_un_autre(self):
        d, final = self.creer(relecture_modele="Opus"), self.tmp / "final"
        with self.assertRaises(SystemExit):
            livraison.livrer(d, final)
        self.assertFalse(final.exists())
        for f in ("texte-redige.md", "resume.md", "images/1.png"):
            (d / f).write_text("v1", encoding="utf-8")
        cible = livraison.livrer(d, final)
        self.assertEqual(
            sorted(f.relative_to(cible).as_posix() for f in cible.rglob("*") if f.is_file()),
            ["images/1.png", "texte-redige.md"],
        )
        # Une nouvelle version remplace la précédente, avec le PDF fait entre-temps.
        (d / "texte-redige.md").write_text("v2", encoding="utf-8")
        (d / "document.pdf").write_text("pdf", encoding="utf-8")
        self.assertEqual(livraison.livrer(d, final), cible)
        self.assertEqual((cible / "texte-redige.md").read_text(encoding="utf-8"), "v2")
        self.assertTrue((cible / "Cours d'essai.pdf").exists())
        # Le PDF seul, à côté d'un fichier du même nom qui n'est pas à nous.
        seul = self.tmp / "seul"
        self.assertEqual(livraison.livrer(d, seul, pdf_seul=True), (seul / "Cours d'essai.pdf").resolve())
        # Le nom change : l'ancienne copie est remplacée, un fichier d'une autre origine reste.
        (seul / "à moi.pdf").write_text("x", encoding="utf-8")
        infos = d / "travail" / "infos.json"
        ecrire_json(infos, {**lire_json(infos), "numero": "4", "type": "CM"})
        livraison.livrer(d, seul, pdf_seul=True)
        livraison.livrer(d, final)
        self.assertEqual({f.name for f in seul.iterdir()}, {"à moi.pdf", "CM 4 - Cours d'essai.pdf"})
        self.assertEqual([f.name for f in cible.glob("*.pdf")], ["CM 4 - Cours d'essai.pdf"])
        autre = self.tmp / "autre" / "CM 4 - Cours d'essai.pdf"
        ecrire(autre, "à garder")
        with self.assertRaises(SystemExit):
            livraison.livrer(d, autre.parent, pdf_seul=True)
        self.assertEqual(autre.read_text(encoding="utf-8"), "à garder")
        # Même emplacement que le travail : refusé, rien n'est touché.
        with self.assertRaises(SystemExit):
            livraison.livrer(d, d.parent)

    def test_nom_du_pdf(self):
        self.assertEqual(
            livraison.nom_pdf(
                {
                    "titre": "Tube digestif : IPP / anti-H2 ?",
                    "semestre": "3",
                    "ue_numero": "2.11",
                    "type": "CM",
                    "numero": "4",
                }
            ),
            "S3 - UE 2.11 - CM 4 - Tube digestif IPP anti-H2.pdf",
        )
        self.assertEqual(livraison.nom_pdf({"titre": "Une conférence", "type": "conférence"}), "Une conférence.pdf")
