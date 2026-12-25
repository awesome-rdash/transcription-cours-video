"""Tests du dossier d'export : contenu, liens vers l'audio, ce qu'il retire et ce qu'il laisse, copie livrée."""

import os
import re
from unittest import mock

from banc import AvecExport
from dossier_du_cours.fiche_du_cours import completer
from phase3.dossier import lier_entrees_du_cours
from phase3.dossier.nommer_fichiers_export import TYPES, nom_fichier
from socle.fichiers_de_donnees import copier, ecrire, ecrire_json, lire_json

AUDIO, DONNEES, VIDEO = (f"{TYPES[c][0]}" for c in ("audio", "donnees", "video"))
ANCIENS = ("Cours complet rédigé", "Résumé du cours", "Corrections et doutes", "Transcription brute non corrigée")
NOM = "CM 4 Cours d'essai"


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
        self.assertFalse([n for n in self.contenu(export) if any(a in n for a in ANCIENS)])
        # Le pivot, lui, ne sait rien des exports.
        self.assertFalse([n for n in noms if n in (d / "pivot.json").read_text(encoding="utf-8")])

    def test_un_export_relance_ne_perd_ni_ne_change_rien(self):
        d = self.cours()
        export, _ = self.exporter(d)
        avant = self.contenu(export)
        self.assertEqual(self.exporter(d)[0], export)
        self.assertEqual(self.contenu(export), avant)

    def test_les_markdown_d_un_ancien_export_partent(self):
        d, cle = self.cours(), self.tmp / "clé"
        brute = (d / "transcription-brute.md").read_bytes()
        for dossier, options in ((self.exporter(d)[0], ()), (self.exporter(d, cle)[0], (cle,))):
            f = self.fichier(dossier, DONNEES)
            donnees = lire_json(f)
            for cle_, libelle in zip(("texte", "resume", "corrections", "transcription"), ANCIENS):
                nom = f"Cours d'essai - {libelle}.md"
                ecrire(dossier / nom, "ancien")
                donnees["fichiers"][cle_] = {"nom": nom, "version": "provisoire"}
            ecrire_json(f, donnees)
            ecrire(dossier / "à moi.md", "x")
            self.exporter(d, *options)
            self.assertEqual([x.name for x in dossier.glob("*.md")], ["à moi.md"])
        self.assertEqual((d / "transcription-brute.md").read_bytes(), brute)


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
        self.assertEqual(export.name, "CM 4 Cours d'essai")
        (export / "à moi.pdf").write_bytes(b"x")
        completer(d, {"titre": "Titre corrigé"})
        self.pivot(d)
        nouveau = self.exporter(d)[0]
        self.assertEqual((nouveau.name, export.exists()), ("CM 4 Titre corrigé", False))
        noms = set(self.contenu(nouveau))
        self.assertEqual({n for n in noms if not n.startswith("CM 4 Titre corrigé - ")}, {"à moi.pdf"})
        self.assertEqual(len(noms), 3)  # les données, l'audio, et celui de la personne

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
        self.assertEqual([self.exporter(d)[0].name for d in (un, deux)], [NOM, f"{NOM} (2)"])
        # Chacun reprend le sien, même quand le premier n'est plus là.
        self.assertEqual([self.exporter(d)[0].name for d in (deux, un)], [f"{NOM} (2)", NOM])
        (self.tmp / "Exports" / NOM).rename(self.tmp / "ailleurs")
        self.assertEqual(self.exporter(deux)[0].name, f"{NOM} (2)")

    def test_le_meme_cours_une_autre_annee(self):
        def noms(*dates, **infos):
            self.n = getattr(self, "n", 0) + 1
            cours = [
                self.cours(id=f"essai:{self.n}-{i}", type="CM", numero=self.n, date_video=date, **infos)
                for i, date in enumerate(dates)
            ]
            ecrits = [self.exporter(d)[0].name for d in cours]
            # Chacun garde le sien au prochain export.
            self.assertEqual([self.exporter(d)[0].name for d in reversed(cours)], ecrits[::-1])
            return [e.removeprefix(f"CM {self.n} Cours d'essai") for e in ecrits]

        self.assertEqual(noms("2024-11-05", "2025-11-05"), ["", " (2025)"])
        self.assertEqual(noms("2025-11-05", "2025-12-05"), ["", " (2)"])
        self.assertEqual(noms("2024-11-05", None), ["", " (2)"])
        extraits = [{"titre": "V", "debut": 0, "fin": 60}]
        self.assertEqual(noms("2024-11-05", "2025-11-05", extraits=extraits), ["", " (2)"])

    def test_un_titre_qui_finit_par_un_numero(self):
        un, deux = (self.cours(id=f"essai:{n}", titre="Noyaux (2)") for n in (1, 2))
        for _ in range(2):
            self.assertEqual([self.exporter(d)[0].name for d in (un, deux)], ["Noyaux (2)", "Noyaux (2) (2)"])

    def test_un_ancien_dossier_prend_le_nouveau_nom(self):
        d = self.cours(type="CM", numero="4")
        export, _ = self.exporter(d)
        ancien = export.rename(export.with_name("CM 4"))
        ecrire_json(d / "exports.json", {**lire_json(d / "exports.json"), "dossier": str(ancien)})
        self.assertEqual((self.exporter(d)[0], ancien.exists()), (export, False))

    def test_le_dossier_suit_le_numero(self):
        d = self.cours(type="CM", numero="4")
        export, _ = self.exporter(d)
        (export / "à moi.pdf").write_bytes(b"x")
        completer(d, {"numero": "5"})
        self.pivot(d)
        nouveau, _ = self.exporter(d)
        self.assertEqual(
            (nouveau.name, export.exists(), (nouveau / "à moi.pdf").exists()), ("CM 5 Cours d'essai", False, True)
        )
        self.assertEqual(lire_json(d / "exports.json")["dossier"], str(nouveau))


class Livraison(AvecExport):
    def avec_pdf(self, d):
        """Le PDF tel que 3-exporter-pdf.py l'aurait laissé."""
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
        self.assertEqual(livre, (cle / NOM).resolve())
        noms = sorted(f.stem.partition(" - ")[2] for f in livre.iterdir())
        self.assertEqual(noms, sorted(TYPES[c][0] for c in ("donnees", "pdf")))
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
            {f.name for f in cle.iterdir()},
            {"CM 5 Cours d'essai", "à moi.pdf", "CM 5 Cours d'essai - PDF transcrit.pdf"},
        )
        self.assertTrue(all(f.name.startswith("CM 5 ") for f in (cle / "CM 5 Cours d'essai").iterdir()))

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
        self.assertEqual([f.suffix for f in livre.glob("*(provisoire)*")], [".pdf"])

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
