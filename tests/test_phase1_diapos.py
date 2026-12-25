"""Tests des diapos : détection, doublons, vidéo."""

import json
import subprocess
import sys
import unittest

import numpy as np

from banc import SKILL, AvecDossier
from phase1.diapos import (
    caler_instants_video,
    dedoublonner_diapos,
    detecter_changements_image,
    extraire_images_diapos,
    lire_images_video,
    retirer_bandes_noires,
    titrer_diapos,
)
from phase1.recuperation.recuperer_piste import copier
from socle.fichiers_de_donnees import ecrire_json, lire_json
from socle.horodatages_affiches import hms


def diapo(*blocs, fond=245):
    """Vignette avec un bandeau de modèle commun et des blocs de « texte »."""
    v = np.full((lire_images_video.H, lire_images_video.L), fond, np.uint8)
    v[0:4, :] = 60
    for y, x, largeur in blocs:
        v[y : y + 4, x : x + largeur : 2] = 20
    return v


class Images(unittest.TestCase):
    A1 = diapo((10, 10, 100), (25, 10, 120))
    A2 = diapo((10, 10, 100), (25, 10, 120), (35, 10, 130), (45, 10, 110))
    B = diapo((12, 40, 80), (30, 20, 100), (50, 20, 120), (60, 20, 90))

    def chaine(self, vignettes, pas=2):
        temps = [i * pas for i in range(len(vignettes))]
        plages, fixe = detecter_changements_image.detecter(vignettes, temps, 0.01)
        return dedoublonner_diapos.dedoublonner(
            [{"debut": t, "i": i} for t, i in plages],
            lambda x, y: dedoublonner_diapos.meme_diapo(vignettes[x["i"]], vignettes[y["i"]], fixe),
        )

    def test_animation_fondue_dans_sa_version_complete(self):
        r = self.chaine([self.A1] * 5 + [self.A2] * 5 + [self.B] * 5)
        self.assertEqual(r, [{"debut": 0, "i": 9}, {"debut": 20, "i": 14}])

    def test_deux_diapos_du_meme_modele_restent_distinctes(self):
        self.assertFalse(dedoublonner_diapos.meme_diapo(self.A2, self.B))
        self.assertTrue(dedoublonner_diapos.meme_diapo(self.A1, self.A2))
        self.assertFalse(dedoublonner_diapos.meme_diapo(self.A2, self.A1))

    def test_bandes_noires_ne_fondent_pas_deux_diapos(self):
        def encadrer(v):
            v = v.copy()
            v[:, :20] = v[:, 140:] = 0
            return v

        clair, sombre = np.full((90, 160), 250, np.uint8), np.full((90, 160), 60, np.uint8)
        un, deux = clair.copy(), clair.copy()
        un[30:34, 40:80] = deux[50:54, 40:80] = 0
        sombre[30:34, 40:80] = 250
        for a, b in ((un, deux), (sombre, un)):
            self.assertFalse(dedoublonner_diapos.meme_diapo(encadrer(a), encadrer(b)))
        self.assertTrue(dedoublonner_diapos.meme_diapo(encadrer(un), encadrer(np.minimum(un, deux))))
        self.assertTrue(dedoublonner_diapos.titres_differents({"titre": "Dose A"}, {"titre": "Dose B"}))
        self.assertFalse(dedoublonner_diapos.titres_differents({"titre": "Dose"}, {"titre": None}))

    def test_transition_ignoree(self):
        fondu = ((self.A1.astype(int) + self.B) // 2).astype(np.uint8)
        r = self.chaine([self.A1] * 5 + [fondu] + [self.B] * 5)
        self.assertEqual([d["i"] for d in r], [4, 10])

    def test_camera_dans_un_coin_ignoree(self):
        alea = np.random.default_rng(1)

        def camera(v):
            v = v.copy()
            v[60:90, 110:160] = alea.integers(0, 255, (30, 50))
            return v

        self.assertEqual(
            len(self.chaine([camera(self.A1) for _ in range(20)] + [camera(self.B) for _ in range(20)])), 2
        )

    def test_bandes_noires_retirees_sauf_diapo_sombre(self):
        from PIL import Image, ImageDraw

        im = Image.new("RGB", (160, 90), "black")
        im.paste("white", (20, 0, 140, 90))
        self.assertEqual(retirer_bandes_noires.sans_bandes(im).size, (120, 90))
        sombre = Image.new("RGB", (160, 90), "black")
        ImageDraw.Draw(sombre).text((40, 40), "Titre", fill="white")
        self.assertEqual(retirer_bandes_noires.sans_bandes(sombre).size, (160, 90))

    def test_dedoublonnage_par_le_texte(self):
        liste = [
            {"debut": 0, "titre": "Plan", "texte": "un"},
            {"debut": 9, "titre": "Plan", "texte": "un deux"},
            {"debut": 12, "titre": "", "texte": ""},
            {"debut": 20, "titre": "Plan", "texte": "autre"},
        ]
        r = dedoublonner_diapos.dedoublonner(liste, dedoublonner_diapos.meme_texte)
        self.assertEqual([(d["debut"], d["texte"]) for d in r], [(0, "un deux"), (20, "autre")])


class Video(AvecDossier):
    """Une petite vidéo fabriquée ici, du fichier jusqu'aux images."""

    def fabriquer(self):
        import av

        chemin = self.tmp / "source.mp4"
        with av.open(str(chemin), "w") as c:
            v = c.add_stream("mpeg4", rate=5)
            v.width, v.height, v.pix_fmt, v.gop_size = 640, 360, "yuv420p", 10
            s = c.add_stream("aac", rate=16000)
            s.layout = "mono"
            for i in range(150):
                grise = [Images.A1, Images.A2, Images.B][i // 50].repeat(4, 0).repeat(4, 1)
                for p in v.encode(av.VideoFrame.from_ndarray(np.stack([grise] * 3, -1), format="rgb24")):
                    c.mux(p)
            for i in range(30):
                son = av.AudioFrame.from_ndarray(np.zeros((1, 16000), np.float32), format="fltp", layout="mono")
                son.sample_rate, son.pts = 16000, i * 16000
                for p in s.encode(son):
                    c.mux(p)
            for flux in (v, s):
                for p in flux.encode():
                    c.mux(p)
        return chemin

    def test_audio_puis_images(self):
        source, d = self.fabriquer(), self.creer()
        audio, fin = copier(str(source), d, "audio", debut=10, duree=5)
        self.assertEqual(audio.name, "audio.m4a")
        self.assertAlmostEqual(fin, 5, delta=0.2)
        vignettes, temps = lire_images_video.parcourir(source)
        plages, fixe = detecter_changements_image.detecter(vignettes, temps, 0.01)
        gardees = dedoublonner_diapos.dedoublonner(
            [{"debut": t, "titre": None, "i": i} for t, i in plages],
            lambda x, y: dedoublonner_diapos.meme_diapo(vignettes[x["i"]], vignettes[y["i"]], fixe),
        )
        self.assertEqual(len(gardees), 2)
        self.assertAlmostEqual(gardees[1]["debut"], 20, delta=2.1)
        extraire_images_diapos.enregistrer(
            d,
            gardees,
            lire_images_video.lire_images(
                caler_instants_video.lire_sources(d, source), [temps[g.pop("i")] for g in gardees]
            ),
        )
        titrer_diapos.titrer(d, {"1": "Première diapo", "2": "Été : l'eau"})
        self.assertEqual(
            sorted(f.name[4:] for f in (d / "images").iterdir()),
            sorted(["00-00-00_premiere-diapo.png", f"{hms(gardees[1]['debut'], '-')}_ete-l-eau.png"]),
        )

    def test_horodatages_de_la_plateforme(self):
        source, d = self.fabriquer(), self.creer()
        liste = [
            {"t": 0, "titre": "Plan", "texte": "a"},
            {"t": 10, "titre": "", "texte": "a b"},
            {"t": 20, "titre": "Suite", "texte": "c"},
        ]
        r = subprocess.run(
            [sys.executable, str(SKILL / "scripts" / "1-extraire-diapos.py"), "horodatages", str(d), str(source)],
            input=json.dumps(liste),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        x = lire_json(d / "sources" / "diapos.json")
        self.assertEqual([(i["debut"], i["titre"], i["texte"]) for i in x], [(0, "Plan", "a b"), (20, "Suite", "c")])

    def test_video_decalee_par_le_montage(self):
        source, d = self.fabriquer(), self.creer()
        # Cours monté : 0-8 s du cours = 11-19 s de la vidéo, puis 8-15 s = 21-28 s ; rien après.
        ecrire_json(
            d / "sources" / "horodatages.json",
            {
                "videos": [{"fichier": str(source), "segments": [[0, 11, 8], [8, 21, 15]]}],
                "diapos": [{"t": 0}, {"t": 8}, {"t": 20, "titre": "hors vidéo", "texte": "x"}],
            },
        )
        r = subprocess.run(
            [sys.executable, str(SKILL / "scripts" / "1-extraire-diapos.py"), "horodatages", str(d)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        x = lire_json(d / "sources" / "diapos.json")
        self.assertEqual([(i["debut"], bool(i["image"])) for i in x], [(0, True), (8, True), (20, False)])
        for i, reference in zip(
            x, lire_images_video.lire_images(caler_instants_video.lire_sources(d, source), [18.3, 27.9])
        ):
            montree = next(lire_images_video.lire_images(caler_instants_video.lire_sources(d, d / i["image"]), [0]))
            self.assertFalse(
                detecter_changements_image.changes(
                    lire_images_video.vignette(reference), lire_images_video.vignette(montree)
                ).any()
            )

    def test_retirer_une_image_qui_n_est_pas_une_diapo(self):
        source, d = self.fabriquer(), self.creer()
        extraire_images_diapos.enregistrer(
            d,
            [{"debut": 0, "titre": None}, {"debut": 20, "titre": None}],
            lire_images_video.lire_images(caler_instants_video.lire_sources(d, source), [15, 25]),
        )
        planche = d / "sources" / "planche-01.png"
        avant = planche.read_bytes()
        self.assertEqual([x["n"] for x in titrer_diapos.titrer(d, {"1": "A", "2": None})], [1])
        self.assertEqual(len(list((d / "images").iterdir())), 1)
        # Une planche aux anciens numéros ferait donner le titre d'une diapo à sa voisine.
        self.assertNotEqual(planche.read_bytes(), avant)
