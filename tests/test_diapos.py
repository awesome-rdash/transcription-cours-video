"""Tests des diapos : détection, doublons, vidéo, support fourni."""

import json
import subprocess
import sys
import unittest

import numpy as np

from banc import SKILL, AvecDossier, muet, seg
from diapos import bandes, calage, detection, doublons, extraction, titres, video
from diapos.support import choix, remplacement
from recuperation.flux import copier
from redaction.lots import ecrire_lots
from socle.fichiers import ecrire, ecrire_json, lire_json
from socle.temps import hms
from texte_de_travail.contenu_du_cours import Cours


def diapo(*blocs, fond=245):
    """Vignette avec un bandeau de modèle commun et des blocs de « texte »."""
    v = np.full((video.H, video.L), fond, np.uint8)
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
        plages, fixe = detection.detecter(vignettes, temps, 0.01)
        return doublons.dedoublonner(
            [{"debut": t, "i": i} for t, i in plages],
            lambda x, y: doublons.meme_diapo(vignettes[x["i"]], vignettes[y["i"]], fixe),
        )

    def test_animation_fondue_dans_sa_version_complete(self):
        r = self.chaine([self.A1] * 5 + [self.A2] * 5 + [self.B] * 5)
        self.assertEqual(r, [{"debut": 0, "i": 9}, {"debut": 20, "i": 14}])

    def test_deux_diapos_du_meme_modele_restent_distinctes(self):
        self.assertFalse(doublons.meme_diapo(self.A2, self.B))
        self.assertTrue(doublons.meme_diapo(self.A1, self.A2))
        self.assertFalse(doublons.meme_diapo(self.A2, self.A1))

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
            self.assertFalse(doublons.meme_diapo(encadrer(a), encadrer(b)))
        self.assertTrue(doublons.meme_diapo(encadrer(un), encadrer(np.minimum(un, deux))))
        self.assertTrue(doublons.titres_differents({"titre": "Dose A"}, {"titre": "Dose B"}))
        self.assertFalse(doublons.titres_differents({"titre": "Dose"}, {"titre": None}))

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
        self.assertEqual(bandes.sans_bandes(im).size, (120, 90))
        sombre = Image.new("RGB", (160, 90), "black")
        ImageDraw.Draw(sombre).text((40, 40), "Titre", fill="white")
        self.assertEqual(bandes.sans_bandes(sombre).size, (160, 90))

    def test_dedoublonnage_par_le_texte(self):
        liste = [
            {"debut": 0, "titre": "Plan", "texte": "un"},
            {"debut": 9, "titre": "Plan", "texte": "un deux"},
            {"debut": 12, "titre": "", "texte": ""},
            {"debut": 20, "titre": "Plan", "texte": "autre"},
        ]
        r = doublons.dedoublonner(liste, doublons.meme_texte)
        self.assertEqual([(d["debut"], d["texte"]) for d in r], [(0, "un deux"), (20, "autre")])


class Support(AvecDossier):
    """Un support PDF fabriqué ici, et des captures floues de ses pages, avec bandes noires."""

    def page(self, titre, lignes, fond="white", encre="black"):
        from PIL import Image, ImageDraw, ImageFont

        im = Image.new("RGB", (960, 720), fond)
        for k, x in enumerate([titre, *lignes]):
            ImageDraw.Draw(im).text((60, 50 + 110 * k), x, fill=encre, font=ImageFont.load_default(56))
        return im

    def capture(self, page):
        from PIL import Image

        im = Image.new("RGB", (640, 360))
        im.paste(page.resize((320, 240)).resize((480, 360)), (80, 0))
        return im

    def test_pages_identiques_prises_et_pages_differentes_proposees(self):
        from PIL import Image, ImageDraw

        pages = [
            self.page("Titre", ["Cours"], "darkred", "white"),
            self.page("Dose A", ["Sachet 5 g", "Eau 200 mL"]),
            self.page("Dose B", ["Sachet 10 g", "Eau 200 mL"]),
            self.page("Signes", ["Soif", "Fatigue", "Pli"]),
            self.page("Plan", ["Un", "Deux"]),
            self.page("Fin", ["Questions"]),
        ]
        pdf_ = self.tmp / "support.pdf"
        pages[0].save(pdf_, save_all=True, append_images=pages[1:])
        annotee = pages[3].copy()
        ImageDraw.Draw(annotee).ellipse((40, 150, 500, 330), outline="red", width=12)
        vues = [pages[0], pages[2], annotee, None, pages[1]]
        camera = Image.fromarray(np.random.default_rng(1).integers(0, 255, (9, 16, 3), np.uint8)).resize((640, 360))
        d = self.creer(contenu_verifie=True)
        fiche = []
        for n, v in enumerate(vues, 1):
            (camera if v is None else self.capture(v)).save(d / "images" / f"{n}.png")
            fiche.append({"n": n, "debut": n * 10.0, "titre": None, "texte": None, "image": f"images/{n}.png"})
        ecrire_json(d / "sources" / "diapos.json", fiche)

        def etat():
            supports = [x.get("support") or {} for x in lire_json(d / "sources" / "diapos.json")]
            return [(s.get("page"), s.get("pris")) for s in supports]

        def largeur(n):
            with Image.open(d / "images" / f"{n}.png") as im:
                return im.size[0]

        attendu = [(1, "page"), (3, "page"), (4, "capture"), (None, None), (2, "page")]
        remplacement.remplacer(d, [pdf_])
        self.assertEqual(etat(), attendu)
        self.assertEqual([largeur(n) for n in range(1, 6)], [1600, 1600, 640, 640, 1600])
        # Relancer repart des captures d'origine.
        remplacement.remplacer(d, [pdf_])
        self.assertEqual(etat(), attendu)
        self.assertEqual(choix.choisir(d, {3, 4}, "page"), [3])
        self.assertEqual(choix.choisir(d, {1}, "capture"), [1])
        self.assertEqual((largeur(1), largeur(3)), (640, 1600))
        # Un fichier illisible ne touche à rien.
        avant = etat()
        (self.tmp / "abime.pdf").write_bytes(b"rien")
        with self.assertRaises(SystemExit):
            remplacement.remplacer(d, [self.tmp / "abime.pdf"])
        self.assertEqual((etat(), largeur(1)), (avant, 640))
        # Titres, numéros décalés et lots suivent.
        titres.titrer(d, {"1": "Titre", "2": "Dose B", "3": "Signes", "4": None, "5": "Dose A"})
        self.assertEqual(choix.choisir(d, {4}, "capture"), [4])
        ecrire(d / "travail" / "segments.jsonl", json.dumps(seg(21, 25, "Sachet.")) + "\n")
        ecrire_json(d / "travail" / "transcription.json", {"etat": "fini", "modele": "faux"})
        muet(ecrire_lots, Cours(d), 1800)
        lot = (d / "travail" / "lots" / "01.md").read_text(encoding="utf-8")
        self.assertIn("support : support.pdf, page 3\n", lot)
        self.assertIn("page 2 (diffère", lot)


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
        vignettes, temps = video.parcourir(source)
        plages, fixe = detection.detecter(vignettes, temps, 0.01)
        gardees = doublons.dedoublonner(
            [{"debut": t, "titre": None, "i": i} for t, i in plages],
            lambda x, y: doublons.meme_diapo(vignettes[x["i"]], vignettes[y["i"]], fixe),
        )
        self.assertEqual(len(gardees), 2)
        self.assertAlmostEqual(gardees[1]["debut"], 20, delta=2.1)
        extraction.enregistrer(
            d, gardees, video.lire_images(calage.lire_sources(d, source), [temps[g.pop("i")] for g in gardees])
        )
        titres.titrer(d, {"1": "Première diapo", "2": "Été : l'eau"})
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
            [sys.executable, str(SKILL / "scripts" / "2-extraire-diapos.py"), "horodatages", str(d), str(source)],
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
            [sys.executable, str(SKILL / "scripts" / "2-extraire-diapos.py"), "horodatages", str(d)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        x = lire_json(d / "sources" / "diapos.json")
        self.assertEqual([(i["debut"], bool(i["image"])) for i in x], [(0, True), (8, True), (20, False)])
        for i, reference in zip(x, video.lire_images(calage.lire_sources(d, source), [18.3, 27.9])):
            montree = next(video.lire_images(calage.lire_sources(d, d / i["image"]), [0]))
            self.assertFalse(detection.changes(video.vignette(reference), video.vignette(montree)).any())

    def test_retirer_une_image_qui_n_est_pas_une_diapo(self):
        source, d = self.fabriquer(), self.creer()
        extraction.enregistrer(
            d,
            [{"debut": 0, "titre": None}, {"debut": 20, "titre": None}],
            video.lire_images(calage.lire_sources(d, source), [15, 25]),
        )
        planche = d / "sources" / "planche-01.png"
        avant = planche.read_bytes()
        self.assertEqual([x["n"] for x in titres.titrer(d, {"1": "A", "2": None})], [1])
        self.assertEqual(len(list((d / "images").iterdir())), 1)
        # Une planche aux anciens numéros ferait donner le titre d'une diapo à sa voisine.
        self.assertNotEqual(planche.read_bytes(), avant)
