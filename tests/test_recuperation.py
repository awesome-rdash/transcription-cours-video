"""Tests de la récupération : adresse du flux, extrait, sous-titres."""

import subprocess
import sys

from banc import SKILL, AvecDossier, seg
from recuperation import sous_titres
from sources_du_cours.recadrer_horodatages import recadrer, recadrer_segments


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

    def test_horodatages_d_un_extrait(self):
        d = [{"t": t} for t in (0, 50, 130, 200, 700)]
        self.assertEqual([x["t"] for x in recadrer(d, 100, 300)], [0, 30, 100])
        self.assertEqual(recadrer(d), d)

    def test_segments_d_un_extrait(self):
        s = [[0, 213, 1000], [1000, 1300, 4000]]
        self.assertEqual(recadrer_segments(s), (0, None, s))
        self.assertEqual(recadrer_segments(s, 900, 200), (1112, 288, [[0, 1, 100], [100, 188, 200]]))
        self.assertIsNone(recadrer_segments(s, 5000, 10))

    def test_sous_titres(self):
        vtt = (
            "WEBVTT\n\n1\n00:00:01.500 --> 00:00:04.000 align:start\n<v Prof>Bonjour &amp; bienvenue\n\n"
            "00:01:00.000 --> 00:01:02.000\nla suite\nici\n"
        )
        self.assertEqual(
            sous_titres.lire_sous_titres(vtt), [seg(1.5, 4, "Bonjour & bienvenue"), seg(60, 62, "la suite ici")]
        )
