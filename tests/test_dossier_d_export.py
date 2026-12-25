"""Tests du dossier d'export : ce qu'il contient, ses liens vers l'audio, ce qu'il retire et ce qu'il laisse."""

import os
import re
from unittest import mock

from banc import AvecExport
from dossier_du_cours.fiche_du_cours import completer
from phase3.dossier import lier_entrees_du_cours
from phase3.dossier.nommer_fichiers_export import TYPES
from socle.fichiers import copier, ecrire, ecrire_json, lire_json

AUDIO, DONNEES, TEXTE, VIDEO = (f"{TYPES[c][0]}" for c in ("audio", "donnees", "texte", "video"))


class Export(AvecExport):
    def fichier(self, dossier, libelle):
        (trouve,) = dossier.glob(f"* - {libelle}.*")
        return trouve

    def contenu(self, dossier):
        return {f.relative_to(dossier).as_posix(): f.read_bytes() for f in dossier.rglob("*") if f.is_file()}


class Contenu(Export):
    def test_seulement_des_noms_de_la_table_et_les_images(self):
        d = self.preparer(self.REDIGE, exports={"racine": str(self.tmp / "Exports")})
        (d / "sources" / "audio.m4a").write_bytes(b"le son")
        for n in (1, 2):
            (d / "sources" / f"video-{n}.mkv").write_bytes(b"l'image")
        (d / "sources" / "ressource.md").write_text("texte", encoding="utf-8")
        ecrire(d / "images" / "1.png", "x")
        une, deux = lire_json(d / "sources" / "diapos.json")
        ecrire_json(d / "sources" / "diapos.json", [{**une, "image": "images/1.png"}, deux])
        pivot = self.pivot(d)
        export, _ = self.exporter(d)
        libelles = "|".join(re.escape(libelle) for libelle, _ in TYPES.values())
        forme = re.compile(rf"Cours d'essai - ({libelles})( \d+)?\.\w+$|images/")
        self.assertEqual([n for n in self.contenu(export) if not forme.match(n)], [])
        donnees = lire_json(self.fichier(export, DONNEES))
        self.assertEqual({**donnees, "fichiers": 0}, {**pivot, "fichiers": 0})
        # Chaque nom écrit dans les données existe, et rien d'autre n'est là.
        fichiers = donnees["fichiers"]
        noms = [e["nom"] for v in fichiers.values() for e in (v if isinstance(v, list) else [v]) if "nom" in e]
        self.assertEqual({*noms, "images/1.png", self.fichier(export, DONNEES).name}, set(self.contenu(export)))
        self.assertEqual([v["nom"][-6:] for v in fichiers["video"]], [" 1.mkv", " 2.mkv"])
        # Le pivot, lui, ne sait rien des exports.
        self.assertFalse([n for n in noms if n in (d / "pivot.json").read_text(encoding="utf-8")])

    def test_un_export_relance_ne_perd_ni_ne_change_rien(self):
        d = self.cours()
        export, _ = self.exporter(d)
        avant = self.contenu(export)
        self.assertEqual(self.exporter(d)[0], export)
        self.assertEqual(self.contenu(export), avant)

    def test_un_markdown_modifie_ne_change_pas_le_pdf(self):
        d = self.cours()
        export, _ = self.exporter(d)
        page = self.page(d)
        texte = self.fichier(export, TEXTE)
        exporte = texte.read_bytes()
        texte.write_text("modifié à la main", encoding="utf-8")
        self.assertEqual(self.page(d), page)
        self.exporter(d)
        self.assertEqual(texte.read_bytes(), exporte)


class Liens(Export):
    """Un lien physique est le même fichier : écrire dans l'un change l'autre."""

    def test_l_audio_et_la_video_sont_le_meme_fichier(self):
        d = self.preparer(self.REDIGE, exports={"racine": str(self.tmp / "Exports")})
        for nom in ("audio.m4a", "video.mkv"):
            (d / "sources" / nom).write_bytes(b"x")
        self.pivot(d)
        export, _ = self.exporter(d)
        for libelle, nom in ((AUDIO, "audio.m4a"), (VIDEO, "video.mkv")):
            self.assertTrue(self.fichier(export, libelle).samefile(d / "sources" / nom), libelle)
        # Le texte est une copie : le modifier dans l'export ne touche pas au cours.
        brute = self.fichier(export, TYPES["transcription"][0])
        self.assertFalse(brute.samefile(d / "transcription-brute.md"))

    def test_rien_ne_s_ecrit_a_travers_un_lien(self):
        source = self.tmp / "audio.m4a"
        source.write_bytes(b"le son")
        autre = self.tmp / "autre"
        autre.write_bytes(b"autre chose")
        for ecriture in (lambda f: ecrire(f, "texte"), lambda f: copier(autre, f)):
            # Le lien est à la place du fichier à écrire, puis du fichier provisoire laissé par un export coupé.
            for place in ("lien.md", "lien.md.tmp"):
                os.link(source, self.tmp / place)
                ecriture(self.tmp / "lien.md")
                self.assertEqual(source.read_bytes(), b"le son", place)
                self.assertFalse((self.tmp / "lien.md").samefile(source))
                (self.tmp / "lien.md").unlink()

    def test_disque_sans_lien_l_audio_est_copie_pas_la_video(self):
        d = self.preparer(self.REDIGE, exports={"racine": str(self.tmp / "Exports")})
        for nom in ("audio.m4a", "video.mkv"):
            (d / "sources" / nom).write_bytes(b"x")
        self.pivot(d)
        with mock.patch.object(lier_entrees_du_cours, "lier", return_value=False):
            export, _ = self.exporter(d)
            self.assertFalse(self.fichier(export, AUDIO).samefile(d / "sources" / "audio.m4a"))
            self.assertEqual(list(export.glob(f"* - {VIDEO}.*")), [])
            (video,) = lire_json(self.fichier(export, DONNEES))["fichiers"]["video"]
            self.assertIn("ne permet pas de lien", video["absent"])
            self.exporter(d, "--copier-la-video")
        self.assertTrue(self.fichier(export, VIDEO).exists())

    def test_l_audio_n_est_jamais_supprime(self):
        d = self.cours()
        source = d / "sources" / "audio.m4a"
        export, _ = self.exporter(d)
        # Le titre change : l'ancien nom part, l'audio du cours reste.
        completer(d, {"titre": "Autre titre"})
        self.pivot(d)
        self.assertEqual(self.exporter(d)[0].name, "Autre titre")
        self.assertEqual(source.read_bytes(), b"le son")
        # Perdu dans le dossier du cours : celui de l'export est le dernier, il reste, et sous le même nom.
        export = self.exporter(d)[0]
        source.unlink()
        for _ in range(2):
            self.exporter(d)
            self.assertEqual(self.fichier(export, AUDIO).read_bytes(), b"le son")
        self.pivot(d)  # le pivot ne le désigne plus
        self.exporter(d)
        self.assertEqual(self.fichier(export, AUDIO).read_bytes(), b"le son")


class Retrait(Export):
    def test_titre_corrige_l_ancien_part_un_fichier_etranger_reste(self):
        d = self.cours(type="CM", numero="4")
        export, _ = self.exporter(d)
        self.assertEqual(export.name, "CM 4")
        (export / "à moi.pdf").write_bytes(b"x")
        completer(d, {"titre": "Titre corrigé"})
        self.pivot(d)
        self.assertEqual(self.exporter(d)[0], export)
        noms = set(self.contenu(export))
        self.assertEqual({n for n in noms if not n.startswith("CM 4 Titre corrigé - ")}, {"à moi.pdf"})
        self.assertEqual(len(noms), 7)

    def test_un_nom_qui_sort_du_dossier_n_est_jamais_retire(self):
        d = self.cours()
        export, _ = self.exporter(d)
        dehors = self.tmp / "Exports" / "à garder.pdf"
        dehors.write_bytes(b"x")
        f = self.fichier(export, DONNEES)
        for nom in ("../à garder.pdf", str(dehors), "."):
            donnees = lire_json(f)
            ecrire_json(f, {**donnees, "fichiers": {**donnees["fichiers"], "pdf": {"nom": nom, "protege": False}}})
            avant = self.contenu(export)
            with self.assertRaises(SystemExit) as e:
                self.exporter(d)
            self.assertIn("sort du dossier d'export", str(e.exception))
            self.assertEqual((dehors.read_bytes(), self.contenu(export)), (b"x", avant))

    def test_un_pdf_plus_ancien_que_le_pivot_est_retire(self):
        d = self.cours()
        export, _ = self.exporter(d)
        f = self.fichier(export, DONNEES)
        pdf = export / "Cours d'essai - PDF transcrit.pdf"
        pdf.write_bytes(b"pdf")
        donnees = lire_json(f)
        ecrire_json(f, {**donnees, "fichiers": {**donnees["fichiers"], "pdf": {"nom": pdf.name, "protege": True}}})
        self.exporter(d)
        self.assertTrue(lire_json(f)["fichiers"]["pdf"]["protege"])
        os.utime(pdf, (1, 1))
        self.assertIn("le refaire", self.exporter(d)[1])
        self.assertFalse(pdf.exists())
        self.assertNotIn("pdf", lire_json(f)["fichiers"])


class Place(Export):
    def test_deux_cours_au_meme_endroit(self):
        un = self.cours(id="essai:1", type="CM", numero="4")
        deux = self.cours(id="essai:2", type="CM", numero="4")
        self.assertEqual([self.exporter(d)[0].name for d in (un, deux)], ["CM 4", "CM 4 (2)"])
        # Chacun reprend le sien, même quand le premier n'est plus là.
        self.assertEqual([self.exporter(d)[0].name for d in (deux, un)], ["CM 4 (2)", "CM 4"])
        (self.tmp / "Exports" / "CM 4").rename(self.tmp / "ailleurs")
        self.assertEqual(self.exporter(deux)[0].name, "CM 4 (2)")

    def test_le_dossier_suit_le_numero(self):
        d = self.cours(type="CM", numero="4")
        export, _ = self.exporter(d)
        (export / "à moi.pdf").write_bytes(b"x")
        completer(d, {"numero": "5"})
        self.pivot(d)
        nouveau, _ = self.exporter(d)
        self.assertEqual((nouveau.name, export.exists(), (nouveau / "à moi.pdf").exists()), ("CM 5", False, True))
        self.assertEqual(lire_json(d / "exports.json")["dossier"], str(nouveau))
