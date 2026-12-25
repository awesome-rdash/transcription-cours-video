"""Tests de la récupération : adresse du flux, sous-titres jusqu'à leur prise par la transcription, vidéo supprimée."""

import json
import subprocess
import sys
from importlib import import_module
from pathlib import Path
from unittest import mock

from banc import SKILL, AvecDossier, muet, seg
from phase1.recuperation import lire_sous_titres
from phase1.recuperation.lire_sous_titres import importer_sous_titres
from phase1.recuperation.supprimer_video import nettoyer
from phase2a.transcription.segments_depuis_sous_titres import prendre_sous_titres
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json, lire_jsonl

VTT = (
    "WEBVTT\n\n1\n00:00:01.500 --> 00:00:04.000 align:start\n<v Prof>Bonjour &amp; bienvenue\n\n"
    "00:01:00.000 --> 00:01:02.000\nla suite\nici\n"
)
PASSAGES = [seg(1.5, 4, "Bonjour & bienvenue"), seg(60, 62, "la suite ici")]


class Adresses(AvecDossier):
    def test_l_adresse_du_flux_ne_sort_jamais(self):
        d = self.creer()
        adresse = "https://127.0.0.1:9/secret-jeton/master.m3u8"
        r = subprocess.run(
            [sys.executable, str(SKILL / "scripts" / "1-recuperer-video.py"), "audio", str(d), "-"],
            input=adresse,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("secret-jeton", r.stdout + r.stderr)
        for f in self.tmp.rglob("*"):
            if f.is_file():
                self.assertNotIn(b"secret-jeton", f.read_bytes())


class SousTitres(AvecDossier):
    def importer(self, d):
        ecrire(self.tmp / "cours.vtt", VTT)
        return importer_sous_titres(d, str(self.tmp / "cours.vtt"), "fr")

    def lancer(self, d):
        with mock.patch.object(sys, "argv", ["2a-transcrire-audio.py", "lancer", str(d)]):
            return muet(import_module("2a-transcrire-audio").main)[1]

    def test_lire(self):
        self.assertEqual(lire_sous_titres.lire_sous_titres(VTT), PASSAGES)

    def test_la_phase_1_n_ecrit_que_dans_sources(self):
        d = self.creer()
        self.assertEqual(self.importer(d), (2, "fournis avec la vidéo"))
        entete = {"langue": "fr", "origine": "fournis avec la vidéo"}
        self.assertEqual(lire_jsonl(d / "sources" / "sous-titres.jsonl"), [entete, *PASSAGES])
        self.assertEqual((d / "sources" / "sous-titres-origine.vtt").read_text(encoding="utf-8"), VTT)
        self.assertEqual(list((d / "travail").iterdir()), [])
        with self.assertRaises(SystemExit):
            self.importer(d)

    def test_youtube_garde_le_fichier_recu(self):
        evenements = {"events": [{"tStartMs": 1000, "dDurationMs": 500, "segs": [{"utf8": "Bonjour"}]}, {}]}

        class Faux:
            def extract_info(self, url, download):
                ecrire(Path(self.tmp) / "st.fr.json3", json.dumps(evenements))
                return {"subtitles": {}}

        def youtube(outtmpl, **_):
            faux = Faux()
            faux.tmp = str(Path(outtmpl).parent)
            return faux

        d = self.creer()
        with mock.patch.object(lire_sous_titres, "youtube", youtube):
            rendu = importer_sous_titres(d, "https://youtu.be/abcdefghijk", "fr")
        self.assertEqual(rendu, (1, "automatiques de YouTube"))
        self.assertEqual(lire_json(d / "sources" / "sous-titres-origine.json3"), evenements)
        self.assertEqual(lire_jsonl(d / "sources" / "sous-titres.jsonl")[1], seg(1, 1.5, "Bonjour"))

    def test_la_transcription_les_prend_sans_whisper(self):
        d = self.creer()
        self.importer(d)
        with mock.patch.dict(sys.modules, {"faster_whisper": None}):  # l'importer échouerait
            self.assertIn("pris dans les sous-titres", self.lancer(d))
            self.assertIn("déjà terminée", self.lancer(d))
        self.assertEqual(lire_jsonl(d / "travail" / "segments.jsonl"), PASSAGES)
        fiche = lire_json(d / "travail" / "transcription.json")
        fiche.pop("date")
        attendu = {"etat": "fini", "modele": "sous-titres fournis avec la vidéo", "langue": "fr"}
        self.assertEqual(fiche, {**attendu, "duree_audio": 62, "mots": 6})

    def test_une_transcription_commencee_n_est_pas_remplacee(self):
        d = self.creer()
        ecrire_json(d / "travail" / "transcription.json", {"etat": "en cours"})
        with self.assertRaises(SystemExit) as e:
            self.importer(d)
        self.assertIn("existent déjà", str(e.exception))
        ecrire(d / "sources" / "sous-titres.jsonl", json.dumps({"langue": "fr", "origine": "x"}) + "\n")
        self.assertFalse(prendre_sous_titres(d))


class Suppression(AvecDossier):
    def test_la_video_part_l_audio_reste(self):
        d = self.creer()
        for n in ("audio.m4a", "video.mkv", "diapos.json"):
            (d / "sources" / n).write_text("x", encoding="utf-8")
        self.assertEqual(nettoyer(d), ["video.mkv"])
        for n in ("audio.m4a", "diapos.json"):
            self.assertTrue((d / "sources" / n).exists(), n)
