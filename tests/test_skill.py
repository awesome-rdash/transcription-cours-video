"""Tests sans réseau ni modèle. À lancer avec le Python de l'environnement du skill :

<python> -m unittest discover -s tests
"""

import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from http.client import HTTPConnection
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

RACINE = Path(__file__).resolve().parent.parent
SKILL = RACINE / "skills" / "transcription-cours-video"
MAISON = tempfile.TemporaryDirectory()
os.environ["TRANSCRIPTION_COURS_MAISON"] = MAISON.name
sys.path.insert(0, str(SKILL / "scripts"))

import numpy as np  # noqa: E402

import commun  # noqa: E402
import images  # noqa: E402
import mise_en_page  # noqa: E402
import redaction  # noqa: E402

# Un nom qui commence par un chiffre ne s'importe pas avec « import ».
cours = import_module("0-suivre-cours")
recuperer = import_module("1-recuperer-video")
diapos = import_module("2-extraire-diapos")
support = import_module("2-analyser-support")
transcrire = import_module("3-transcrire-audio")
decoupage = import_module("4-decouper-en-lots")
ecoute = import_module("6-ecouter-et-corriger")
doutes = import_module("6-trancher-doutes")
pdf = import_module("7-creer-pdf")
livraison = import_module("8-livrer-fichiers")


def seg(debut, fin, texte="mot"):
    return {"debut": debut, "fin": fin, "texte": texte}


def muet(f, *a, **k):
    sortie = io.StringIO()
    with redirect_stdout(sortie):
        r = f(*a, **k)
    return r, sortie.getvalue()


class AvecDossier(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        cours.REGISTRE.unlink(missing_ok=True)

    def creer(self, **infos):
        return cours.creer(self.tmp, {"titre": "Cours d'essai", "id": "essai:1", **infos})[0]


class Decoupage(unittest.TestCase):
    D = [
        {"n": 1, "debut": 5, "titre": "A"},
        {"n": 2, "debut": 30, "titre": "B"},
        {"n": 3, "debut": 31, "titre": "C"},
        {"n": 4, "debut": 60, "titre": "D"},
    ]

    def test_chaque_passage_va_a_la_diapo_affichee_en_son_milieu(self):
        p = redaction.decouper([seg(0, 4), seg(6, 29), seg(28, 40), seg(58, 61), seg(59, 65)], self.D)
        self.assertEqual([len(s) for _, s in p], [2, 0, 2, 1])

    def test_aucun_passage_perdu_ni_double(self):
        segments = [seg(i, i + 1.5, f"m{i}") for i in range(0, 90)]
        p = redaction.decouper(segments, self.D)
        self.assertEqual([s for _, ss in p for s in ss], segments)
        lots = decoupage.en_lots(p, 20)
        self.assertEqual([x for lot in lots for x in lot], p)

    def test_sans_diapo_des_parties_de_dix_minutes(self):
        p = redaction.decouper([seg(0, 10), seg(700, 710), seg(1300, 1310)], [])
        self.assertEqual([d["debut"] for d, _ in p], [0, 600, 1200])
        self.assertEqual([len(s) for _, s in p], [1, 1, 1])


def diapo(*blocs, fond=245):
    """Vignette avec un bandeau de modèle commun et des blocs de « texte »."""
    v = np.full((diapos.H, diapos.L), fond, np.uint8)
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
        plages, fixe = diapos.detecter(vignettes, temps, 0.01)
        return diapos.dedoublonner(
            [{"debut": t, "i": i} for t, i in plages],
            lambda x, y: diapos.meme_diapo(vignettes[x["i"]], vignettes[y["i"]], fixe),
        )

    def test_animation_fondue_dans_sa_version_complete(self):
        r = self.chaine([self.A1] * 5 + [self.A2] * 5 + [self.B] * 5)
        self.assertEqual(r, [{"debut": 0, "i": 9}, {"debut": 20, "i": 14}])

    def test_deux_diapos_du_meme_modele_restent_distinctes(self):
        self.assertFalse(diapos.meme_diapo(self.A2, self.B))
        self.assertTrue(diapos.meme_diapo(self.A1, self.A2))
        self.assertFalse(diapos.meme_diapo(self.A2, self.A1))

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
            self.assertFalse(diapos.meme_diapo(encadrer(a), encadrer(b)))
        self.assertTrue(diapos.meme_diapo(encadrer(un), encadrer(np.minimum(un, deux))))
        self.assertTrue(diapos.titres_differents({"titre": "Dose A"}, {"titre": "Dose B"}))
        self.assertFalse(diapos.titres_differents({"titre": "Dose"}, {"titre": None}))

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
        self.assertEqual(images.sans_bandes(im).size, (120, 90))
        sombre = Image.new("RGB", (160, 90), "black")
        ImageDraw.Draw(sombre).text((40, 40), "Titre", fill="white")
        self.assertEqual(images.sans_bandes(sombre).size, (160, 90))

    def test_dedoublonnage_par_le_texte(self):
        liste = [
            {"debut": 0, "titre": "Plan", "texte": "un"},
            {"debut": 9, "titre": "Plan", "texte": "un deux"},
            {"debut": 12, "titre": "", "texte": ""},
            {"debut": 20, "titre": "Plan", "texte": "autre"},
        ]
        r = diapos.dedoublonner(liste, diapos.meme_texte)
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
        d = self.creer()
        fiche = []
        for n, v in enumerate(vues, 1):
            (camera if v is None else self.capture(v)).save(d / "images" / f"{n}.png")
            fiche.append({"n": n, "debut": n * 10.0, "titre": None, "texte": None, "image": f"images/{n}.png"})
        commun.ecrire_json(d / "travail" / "diapos.json", fiche)

        def etat():
            supports = [x.get("support") or {} for x in commun.lire_json(d / "travail" / "diapos.json")]
            return [(s.get("page"), s.get("pris")) for s in supports]

        def largeur(n):
            with Image.open(d / "images" / f"{n}.png") as im:
                return im.size[0]

        attendu = [(1, "page"), (3, "page"), (4, "capture"), (None, None), (2, "page")]
        support.remplacer(d, [pdf_])
        self.assertEqual(etat(), attendu)
        self.assertEqual([largeur(n) for n in range(1, 6)], [1600, 1600, 640, 640, 1600])
        # Relancer repart des captures d'origine.
        support.remplacer(d, [pdf_])
        self.assertEqual(etat(), attendu)
        self.assertEqual(support.choisir(d, {3, 4}, "page"), [3])
        self.assertEqual(support.choisir(d, {1}, "capture"), [1])
        self.assertEqual((largeur(1), largeur(3)), (640, 1600))
        # Un fichier illisible ne touche à rien.
        avant = etat()
        (self.tmp / "abime.pdf").write_bytes(b"rien")
        with self.assertRaises(SystemExit):
            support.remplacer(d, [self.tmp / "abime.pdf"])
        self.assertEqual((etat(), largeur(1)), (avant, 640))
        # Titres, numéros décalés et lots suivent.
        diapos.titrer(d, {"1": "Titre", "2": "Dose B", "3": "Signes", "4": None, "5": "Dose A"})
        self.assertEqual(support.choisir(d, {4}, "capture"), [4])
        commun.ecrire(d / "travail" / "segments.jsonl", json.dumps(seg(21, 25, "Sachet.")) + "\n")
        commun.ecrire_json(d / "travail" / "transcription.json", {"etat": "fini", "modele": "faux"})
        muet(decoupage.ecrire_lots, redaction.Cours(d), 1800)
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
        audio, fin = recuperer.copier(str(source), d, "audio", debut=10, duree=5)
        self.assertEqual(audio.name, "audio.m4a")
        self.assertAlmostEqual(fin, 5, delta=0.2)
        vignettes, temps = diapos.parcourir(source)
        plages, fixe = diapos.detecter(vignettes, temps, 0.01)
        gardees = diapos.dedoublonner(
            [{"debut": t, "titre": None, "i": i} for t, i in plages],
            lambda x, y: diapos.meme_diapo(vignettes[x["i"]], vignettes[y["i"]], fixe),
        )
        self.assertEqual(len(gardees), 2)
        self.assertAlmostEqual(gardees[1]["debut"], 20, delta=2.1)
        diapos.enregistrer(
            d, gardees, diapos.lire_images(diapos.lire_sources(d, source), [temps[g.pop("i")] for g in gardees])
        )
        diapos.titrer(d, {"1": "Première diapo", "2": "Été : l'eau"})
        self.assertEqual(
            sorted(f.name[4:] for f in (d / "images").iterdir()),
            sorted(["00-00-00_premiere-diapo.png", f"{commun.hms(gardees[1]['debut'], '-')}_ete-l-eau.png"]),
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
        x = commun.lire_json(d / "travail" / "diapos.json")
        self.assertEqual([(i["debut"], i["titre"], i["texte"]) for i in x], [(0, "Plan", "a b"), (20, "Suite", "c")])

    def test_video_decalee_par_le_montage(self):
        source, d = self.fabriquer(), self.creer()
        # Cours monté : 0-8 s du cours = 11-19 s de la vidéo, puis 8-15 s = 21-28 s ; rien après.
        commun.ecrire_json(
            d / "travail" / "horodatages.json",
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
        x = commun.lire_json(d / "travail" / "diapos.json")
        self.assertEqual([(i["debut"], bool(i["image"])) for i in x], [(0, True), (8, True), (20, False)])
        for i, reference in zip(x, diapos.lire_images(diapos.lire_sources(d, source), [18.3, 27.9])):
            montree = next(diapos.lire_images(diapos.lire_sources(d, d / i["image"]), [0]))
            self.assertFalse(diapos.changes(diapos.vignette(reference), diapos.vignette(montree)).any())

    def test_retirer_une_image_qui_n_est_pas_une_diapo(self):
        source, d = self.fabriquer(), self.creer()
        diapos.enregistrer(
            d,
            [{"debut": 0, "titre": None}, {"debut": 20, "titre": None}],
            diapos.lire_images(diapos.lire_sources(d, source), [15, 25]),
        )
        self.assertEqual([x["n"] for x in diapos.titrer(d, {"1": "A", "2": None})], [1])
        self.assertEqual(len(list((d / "images").iterdir())), 1)


class FauxModele:
    """Rend un passage de 10 s par tranche d'audio ; peut tomber en panne en route."""

    def __init__(self, panne_apres=None):
        self.panne_apres = panne_apres

    def transcribe(self, audio, **_):
        def passages():
            for k in range(len(audio) // (10 * transcrire.HZ)):
                if k == self.panne_apres:
                    raise RuntimeError("coupure")
                yield SimpleNamespace(
                    start=k * 10, end=k * 10 + 10, text=f" t{int(audio[k * 10 * transcrire.HZ])} ", words=None
                )

        return passages(), SimpleNamespace(language="fr")


class Reprise(AvecDossier):
    # La valeur du son est le numéro de sa tranche : un décalage faux se verrait.
    AUDIO = np.repeat(np.arange(12, dtype=np.float32), 10 * transcrire.HZ)

    def lancer(self, d, modeles, appareil="cpu"):
        etat = commun.lire_json(d / "travail" / "transcription.json", {"modele": "faux", "langue": None})
        with (
            mock.patch.object(transcrire, "lire_audio", return_value=self.AUDIO),
            mock.patch.object(transcrire, "materiel", return_value="test"),
            mock.patch.object(transcrire, "charger_modele", side_effect=modeles),
        ):
            return muet(transcrire.lancer, d, etat, appareil, {})

    def verifier(self, d):
        s = commun.lire_jsonl(d / "travail" / "segments.jsonl")
        self.assertEqual([(x["debut"], x["texte"]) for x in s], [(k * 10.0, f"t{k}") for k in range(12)])
        self.assertEqual(commun.lire_json(d / "travail" / "transcription.json")["etat"], "fini")

    def test_reprend_apres_une_coupure_au_milieu_d_une_ligne(self):
        d = self.creer()
        with self.assertRaises(RuntimeError):
            self.lancer(d, [FauxModele(panne_apres=5)])
        fichier = d / "travail" / "segments.jsonl"
        self.assertEqual(len(commun.lire_jsonl(fichier)), 5)
        with open(fichier, "a", encoding="utf-8", newline="\n") as f:
            f.write('{"debut": 50.0, "fin": 60')
        _, sortie = self.lancer(d, [FauxModele()])
        self.assertIn("Reprise à 00:50, 5 passages", sortie)
        self.verifier(d)

    def test_carte_graphique_en_panne_suite_sur_processeur(self):
        d = self.creer()
        _, sortie = self.lancer(d, [FauxModele(panne_apres=3), FauxModele()], "cuda")
        self.assertIn("Suite sur processeur", sortie)
        self.verifier(d)

    def test_phrases_coupees_sans_perdre_de_mot(self):
        mots = [
            SimpleNamespace(word=f" {m}", start=t, end=t + 0.9)
            for t, m in enumerate("Un deux trois quatre cinq six. Sept huit".split())
        ]
        mots += [SimpleNamespace(word=" neuf", start=20, end=21)] + [
            SimpleNamespace(word=f" m{t}", start=t, end=t + 1) for t in range(21, 60)
        ]
        r = list(
            transcrire.en_phrases(
                [SimpleNamespace(words=mots), SimpleNamespace(words=None, start=70, end=71, text="fin")]
            )
        )
        self.assertEqual("".join(p.text for p in r), "".join(m.word for m in mots) + "fin")
        self.assertEqual([p.text.strip() for p in r[:2]], ["Un deux trois quatre cinq six.", "Sept huit"])
        self.assertTrue(all(p.end - p.start <= 26 for p in r))

    def test_modele_choisi_pour_le_cours(self):
        self.assertEqual(transcrire.modele_du_cours(self.creer()), "large-v3-turbo")
        self.assertEqual(transcrire.modele_du_cours(self.creer(id="essai:2", modele="large-v3")), "large-v3")
        with self.assertRaises(SystemExit):
            transcrire.modele_du_cours(self.creer(id="essai:3", modele="grand"))

    def relire(self, d, modeles, moments, appareil="cpu", present=True):
        with (
            mock.patch.object(transcrire, "lire_audio", return_value=self.AUDIO),
            mock.patch.object(transcrire, "modele_present", return_value=present),
            mock.patch.object(transcrire, "charger_modele", side_effect=modeles),
        ):
            return muet(transcrire.relire, d, {"modele": "large-v3"}, appareil, {}, moments)[1]

    def test_relecture_des_points_a_trancher(self):
        d = self.creer()
        commun.ecrire(d / "travail" / "segments.jsonl", json.dumps(seg(52, 58, "d'un partus")) + "\n")
        self.assertIn("Aucun point", self.relire(d, [], []))
        commun.ecrire(d / "travail" / "lots" / "01.md", "")
        points = [{"t": 60, "type": "doute"}, {"t": 5, "type": "ecart", "decision": "ok"}]
        commun.ecrire(d / "travail" / "lots" / "01.corrections.jsonl", "\n".join(map(json.dumps, points)))
        sortie = self.relire(d, [RuntimeError("mémoire"), FauxModele()], [], "cuda")
        self.assertIn("Suite sur processeur", sortie)
        self.assertEqual(sortie.count("## "), 1)
        # Fenêtre de 50 à 80 s : la première tranche entendue est la 5, à 00:50.
        for present in ("## 01:00", "[00:52] d'un partus", "Relecture par large-v3 :\n[00:50] t5"):
            self.assertIn(present, sortie)
        self.assertEqual(len(commun.lire_jsonl(d / "travail" / "segments.jsonl")), 1)

    def test_relecture_refusee_sans_modele_ou_hors_de_l_audio(self):
        d = self.creer()
        for moments, present in (([10], False), ([500], True)):
            with self.assertRaises(SystemExit):
                self.relire(d, [], moments, present=present)
        self.assertEqual([transcrire.en_secondes(m) for m in ("32:34", " 1:02:12")], [1954, 3732])

    def test_essai_sur_processeur_si_la_carte_graphique_echoue(self):
        with (
            mock.patch.object(transcrire, "lire_audio", return_value=self.AUDIO),
            mock.patch.object(transcrire, "materiel", side_effect=str),
            mock.patch.object(transcrire, "charger_modele", side_effect=[RuntimeError("mémoire"), FauxModele()]),
        ):
            _, sortie = muet(transcrire.tester, self.creer(), {"modele": "large-v3"}, "cuda", {}, None)
        self.assertIn("Essai sur processeur", sortie)
        self.assertIn("Modèle large-v3, cpu", sortie)

    def test_ligne_invalide_au_milieu_signalee(self):
        f = self.tmp / "x.jsonl"
        f.write_text('{"a": 1}\n{"b"\n{"c": 3}\n', encoding="utf-8")
        with self.assertRaises(ValueError):
            commun.lire_jsonl(f)


class Registre(AvecDossier):
    def test_vert_orange_rouge(self):
        d = self.creer(id="youtube:aaaaaaaaaaa")
        videos = [
            {"titre": "Un", "lien": "https://youtu.be/aaaaaaaaaaa", "duree": 60},
            {"titre": "De|ux", "lien": "https://youtu.be/bbbbbbbbbbb"},
        ]

        def t():
            return cours.tableau(videos, commun.lire_json(cours.REGISTRE, {}))

        self.assertIn("| 🟠 | 1 |", t())
        for f in cours.FICHIERS:
            (d / f).write_text("x", encoding="utf-8")
        self.assertIn("| ✅ | 1 |", t())
        self.assertIn("| 🔴 | 2 | [De\\|ux]", t())
        # Le PDF ne compte que s'il a été demandé.
        infos = d / "travail" / "infos.json"
        commun.ecrire_json(infos, {**commun.lire_json(infos), "pdf": "protégé"})
        self.assertIn("| 🟠 | 1 |", t())
        (d / "document.pdf").write_text("x", encoding="utf-8")
        self.assertIn("| ✅ | 1 |", t())
        (d / "resume.md").unlink()
        self.assertIn("| 🟠 | 1 |", t())

    def test_un_cours_deja_commence_est_repris(self):
        d = self.creer()
        self.assertEqual(cours.creer(self.tmp, {"titre": "Autre nom", "id": "essai:1"}), (d, False))
        self.assertNotEqual(cours.creer(self.tmp, {"titre": "Cours d'essai", "id": "essai:2"})[0], d)

    def test_identifiants(self):
        g = "01234567-89ab-cdef-0123-456789abcdef"
        self.assertEqual(
            cours.identifiant(
                {"lien": f"https://x.hosted.panopto.com/Panopto/Pages/Viewer.aspx?id={g.upper()}&start=3"}
            ),
            "panopto:" + g,
        )
        self.assertEqual(
            cours.identifiant({"lien": "https://www.youtube.com/watch?list=x&v=abcdefghijk"}), "youtube:abcdefghijk"
        )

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
        commun.ecrire_json(infos, {**commun.lire_json(infos), "numero": "4", "type": "CM"})
        livraison.livrer(d, seul, pdf_seul=True)
        livraison.livrer(d, final)
        self.assertEqual({f.name for f in seul.iterdir()}, {"à moi.pdf", "CM 4 - Cours d'essai.pdf"})
        self.assertEqual([f.name for f in cible.glob("*.pdf")], ["CM 4 - Cours d'essai.pdf"])
        autre = self.tmp / "autre" / "CM 4 - Cours d'essai.pdf"
        commun.ecrire(autre, "à garder")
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


class AvecTexte(AvecDossier):
    def preparer(self, redige, corrections="", **infos):
        d = self.creer(**{"relecture_modele": "Opus", **infos})
        t = d / "travail"
        commun.ecrire(
            t / "segments.jsonl",
            "".join(
                json.dumps(s) + "\n"
                for s in [seg(0, 9, "On donne 5 mg deux fois."), seg(30, 39, "Attention à la suite.")]
            ),
        )
        commun.ecrire_json(t / "transcription.json", {"etat": "fini", "modele": "faux"})
        commun.ecrire_json(
            t / "diapos.json",
            [
                {"n": 1, "debut": 0, "titre": "Dose", "image": None},
                {"n": 2, "debut": 25, "titre": "Suite", "image": None},
            ],
        )
        muet(decoupage.ecrire_lots, redaction.Cours(d), 1800)
        commun.ecrire(t / "lots" / "01.redige.md", redige)
        commun.ecrire(t / "lots" / "01.resume.md", "## Traitement\n\n- 5 mg\n")
        commun.ecrire(t / "lots" / "01.corrections.jsonl", corrections)
        return d


class Documents(AvecTexte):
    def test_controle_voit_une_dose_inventee_et_une_diapo_oubliee(self):
        ok, sortie = muet(redaction.controler, redaction.Cours(self.preparer("{{diapo 1}}\n\nOn donne 50 mg.")))
        self.assertFalse(ok)
        self.assertIn("manquantes [2]", sortie)
        self.assertIn("nombres absents de la source : ['50']", sortie)
        self.assertIn("non repris : ['5']", sortie)

    def test_controle_accepte_un_texte_fidele(self):
        doute = json.dumps({"t": 30, "type": "doute", "sujet": "terme", "origine": "la suite"}) + "\n"
        d = self.preparer(
            "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}\n\n🗣 Suite [⚠ à vérifier, 00:30].",
            doute,
        )
        ok, sortie = muet(redaction.controler, redaction.Cours(d))
        self.assertTrue(ok, sortie)
        self.assertIn("À REGARDER : 0", sortie)

    def test_pas_de_pdf_tant_qu_un_doute_reste(self):
        corr = "".join(
            json.dumps(x) + "\n"
            for x in [
                {"t": 30, "type": "doute", "origine": "la suite"},
                {"t": 5, "type": "ecart", "origine": "5 mg"},
                {"t": 6, "type": "correction", "origine": "a"},
            ]
        )
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}\n\nSuite [⚠ à vérifier, 00:30].", corr)
        with self.assertRaises(SystemExit) as e:
            muet(pdf.page_html, d)
        self.assertIn("2 doute(s) ou écart(s)", str(e.exception))
        with self.assertRaises(SystemExit):
            doutes.lever(redaction.Cours(d), {"1": "ok", "9": "?"})
        self.assertEqual([x["t"] for x in redaction.a_lever(redaction.Cours(d))], [5, 30])
        self.assertEqual(doutes.lever(redaction.Cours(d), {"1": "garder l'oral"}), 1)
        self.assertEqual(doutes.lever(redaction.Cours(d), {"1": "« la suite » confirmé à l'écoute"}), 0)
        # La marque ⚠ doit avoir quitté le texte.
        with self.assertRaises(SystemExit):
            muet(pdf.page_html, d)
        f = d / "travail" / "lots" / "01.redige.md"
        commun.ecrire(f, f.read_text(encoding="utf-8").replace(" [⚠ à vérifier, 00:30]", ""))
        page, _ = muet(pdf.page_html, d)
        self.assertIn("2 incertitude(s)", page)
        self.assertIn("la suite » confirmé", page)

    def test_un_lot_redige_n_est_jamais_ecrase(self):
        d = self.preparer("{{diapo 1}} {{diapo 2}}")
        with self.assertRaises(SystemExit):
            muet(decoupage.ecrire_lots, redaction.Cours(d), 100)

    def test_pdf_sans_les_champs_facultatifs(self):
        d = self.preparer("## Traitement\n\n{{diapo 1}}\n\n5 mg <b>\n\n{{diapo 2}}")
        page, _ = muet(pdf.page_html, d)
        for absent in ("None", "Semestre", "UE ", "Faites un don", "Ressource associée"):
            self.assertNotIn(absent, page)
        self.assertIn("Cours d&#x27;essai", page)
        self.assertIn("usage personnel, ne pas diffuser", page)
        self.assertNotIn("<dt>Mode</dt>", page)
        self.assertIn("<dt>Sources consultées</dt><dd>aucune</dd>", page)

    def test_pdf_avec_les_champs(self):
        d = self.preparer(
            "{{diapo 1}}\n\n{{diapo 2}}",
            ue_numero="2.11",
            ue_nom="Pharmaco & co",
            semestre="3",
            realise_par="Camille Exemple",
            date_acces="2026-12-01T09:05+01:00",
        )
        page, _ = muet(pdf.page_html, d)
        for present in ("UE 2.11 · Pharmaco &amp; co", "Camille Exemple", "1er décembre 2026 à 9 h 05"):
            self.assertIn(present, page)

    def test_relecture_humaine_ou_son_absence_ecrite_partout(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", relecture_modele="Opus")
        r = {"par": "Zoé & co", "date": "2026-12-01", "ecoutees": 1, "total": 2, "unite": "diapo"}
        for relecture, voulu in (
            (None, "Pas de relecture humaine"),
            (r, "Relecture humaine partielle du texte rédigé, par Zoé & co, le 1er décembre 2026 : 1 diapo sur 2"),
            ({**r, "ecoutees": 2}, "Relecture humaine du texte rédigé, par Zoé & co, le 1er décembre 2026"),
        ):
            cours.completer(d, {"relecture_humaine": relecture})
            page, _ = muet(pdf.page_html, d)
            # Fiche technique et notice.
            self.assertEqual(page.count(voulu.replace("&", "&amp;") + "."), 2)
            for nom in ("texte-redige.md", "resume.md", "corrections.md"):
                self.assertIn(f"- **Relecture** : {voulu}\n", (d / nom).read_text(encoding="utf-8"))
        self.assertNotIn("Pas de relecture humaine", page)
        self.assertNotIn("Relecture", (d / "transcription-brute.md").read_text(encoding="utf-8"))

    def test_paragraphes_trop_longs_signales(self):
        long = "mot " * 61
        self.assertEqual(redaction.controler_longueurs("court\n\n- " + "a " * 40 + "\n    - " + "b " * 40), [])
        self.assertIn("1 paragraphe(s)", redaction.controler_longueurs(f"court\n\n{long}")[0])

    def test_nom_et_page_du_support_ne_sont_pas_des_nombres_du_cours(self):
        source = "## diapo 1 · 00:00 · Dose\nsupport : cours-2024.pdf, page 37\n[00:00] On donne 5 mg."
        self.assertEqual(redaction.controler_nombres("5 mg.", source, [], []), [])

    def test_marque_orale_sur_un_texte_affiche(self):
        fiche = [{"n": 1, "texte": "Effets indésirables :\nhypotension\nToux sèche"}, {"n": 2, "texte": None}]
        texte = (
            "{{diapo 1}}\n\nEffets :\n\n- 🗣 Hypotension\n- 🗣 Toux sèche, surtout nocturne et tenace\n\n"
            "🗣 **À savoir** : effets indésirables.\n\n{{diapo 2}}\n\n🗣 Hypotension."
        )
        problemes = redaction.controler_oral(texte, fiche)
        self.assertEqual(len(problemes), 1)
        self.assertIn("diapo 1", problemes[0])
        self.assertIn("Hypotension", problemes[0])

    def test_encadres_et_icones(self):
        d = self.preparer(
            "{{diapo 1}}\n\n🗣 **Attention** : 5 mg, 2 fois.\n\n**❗ À retenir**, la dose.\n\n"
            "Une **attention** simple.\n\n**À savoir** : la dose.\n\n🗣 **Pas à savoir** : la marque.\n\n"
            "🗣 **Question** : pourquoi ?\n**Réponse** : voilà.\n\n{{diapo 2}}"
        )
        commun.ecrire(d / "travail" / "lots" / "01.resume.md", "- ❗ 5 mg\n")
        page, _ = muet(pdf.page_html, d)
        self.assertRegex(page, r'<p class="encadre attention"><svg.*?</svg>🗣 <strong>Attention</strong> : 5 mg')
        self.assertRegex(page, r'<p class="encadre savoir"><svg.*?</svg><strong>À retenir</strong>, la dose')
        self.assertRegex(page, r'<p class="encadre savoir"><svg.*?</svg><strong>À savoir</strong> : la dose')
        self.assertRegex(page, r'<p class="encadre pas-savoir"><svg.*?</svg>🗣 <strong>Pas à savoir</strong>')
        self.assertRegex(
            page,
            r'<p class="encadre question"><svg.*?</svg>🗣 <strong>Question</strong> : pourquoi \?'
            r"<br><strong>Réponse</strong>",
        )
        self.assertEqual(page.count('class="encadre '), 5)
        self.assertRegex(page, r"<li><svg.*?</svg> 5 mg")
        self.assertNotIn("❗", page)
        self.assertIn("tous tranchés", page)

    def test_bas_de_page(self):
        def lire(**infos):
            contenu = re.search(r'content: "(.*?)"', mise_en_page.pied(infos))[1]
            return re.sub(r"\\([0-9a-f]+) ", lambda m: chr(int(m[1], 16)), contenu)

        cours_complet = {"organisme": "Fac", "ue_numero": "2.11", "semestre": "3", "type": "CM", "numero": "7"}
        self.assertEqual(
            lire(titre="IEC", intervenant="Dr A", date_video="2024-11-18", **cours_complet),
            "Support par : Fac / Dr A / 2024\nS3 - UE 2.11 - CM 7 IEC",
        )
        self.assertEqual(lire(titre="IEC", type="CM", semestre="3"), "S3 - IEC")
        self.assertEqual(lire(titre="IEC", intervenant="A", auteurs_support=["B", "C"]), "Support par : B, C\nIEC")
        self.assertEqual(lire(titre="Vidéo"), "Vidéo")
        self.assertNotIn("</style>", mise_en_page.pied({"titre": 'x"</style>'}))
        self.assertEqual(lire(titre='x"</style>'), 'x"</style>')

    def test_numeros_de_page_du_sommaire(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}")
        page, _ = muet(pdf.page_html, d)
        numerotee = pdf.paginer(page, {"resume": 4, "notice": 9})
        self.assertIn('<a href="#resume"><b>Résumé</b><span class="page">4</span></a>', numerotee)
        self.assertIn('<a href="#notice"><b>Notice</b><span class="page">9</span></a>', numerotee)
        self.assertEqual(numerotee.count('class="page"'), 2)  # ancre sans page connue : lien laissé tel quel
        accent = '<section class="sommaire"><a href="#a-%C3%A9">x</a></section>'
        self.assertIn('x<span class="page">2</span>', pdf.paginer(accent, {"a-é": 2}))

    def test_doute_maintenu_signale_dans_le_pdf(self):
        ecart = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "doute maintenu : la diapo dit autre chose"}
        redige = "{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}"
        d = self.preparer(redige, json.dumps(ecart) + "\n")
        # Une décision « doute maintenu » sans encadré passerait inaperçue du lecteur.
        with self.assertRaises(SystemExit):
            muet(pdf.page_html, d)
        lots = d / "travail" / "lots"
        commun.ecrire(lots / "01.redige.md", redige.replace("5 mg", "🗣 **Doute** : 5 mg"))
        commun.ecrire(lots / "01.resume.md", "- ❓ 5 mg\n")
        page, _ = muet(pdf.page_html, d)
        self.assertRegex(page, r'<p class="encadre doute"><svg.*?</svg>🗣 <strong>Doute</strong> : 5 mg')
        self.assertRegex(page, r"<li><svg.*?</svg> 5 mg")
        self.assertIn("sauf 1 doute(s) maintenu(s)", page)
        self.assertIn("Encadré Doute", page)

    def test_ni_pdf_ni_livraison_sans_relecture_complete(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", relecture_modele=None)
        for refus in (lambda: pdf.page_html(d), lambda: livraison.livrer(d, self.tmp / "final")):
            with self.assertRaises(SystemExit) as e:
                muet(refus)
            self.assertIn("relecture_modele", str(e.exception))
        self.assertFalse((self.tmp / "final").exists())

    def test_notice_selon_le_cours(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", relecture_modele="aucune")
        page, _ = muet(pdf.page_html, d)
        for present in ("Pas d'image de diapo", "Pas de relecture complète.", "Aucun point", "Origine : <span"):
            self.assertIn(present, page)
        self.assertNotIn("Dit à l'oral seulement", page)

        travail = d / "travail"
        commun.ecrire(d / "images" / "a.png", "x")
        fiche = commun.lire_json(travail / "diapos.json")
        fiche[0].update(image="images/a.png", support={"pris": "page", "fichier": "s.pdf", "page": 1})
        fiche[1]["image"] = "images/a.png"
        commun.ecrire_json(travail / "diapos.json", fiche)
        commun.ecrire_json(
            travail / "transcription.json",
            {"etat": "fini", "logiciel": "whisper 1", "modele": "turbo", "mots": 9, "calcul_s": 120},
        )
        points = [{"t": t, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral"} for t in (5, 6)]
        commun.ecrire(travail / "lots" / "01.corrections.jsonl", "".join(json.dumps(p) + "\n" for p in points))
        cours.completer(d, {"relecture_modele": "Opus", "realise_par": "Camille Exemple"})
        page = re.sub(r"</?span[^>]*>", "", muet(pdf.page_html, d)[0])
        for present in (
            "2 diapos : 1 page du support et 1 capture de la vidéo.",
            "9 mots. 2 min de calcul. Logiciel : whisper 1, modèle turbo.",
            "Relecture complète par Opus.",
            "2 points tranchés par Camille Exemple.",
            "Dit à l'oral seulement",
        ):
            self.assertIn(present, page)

    def test_notice_cite_des_scripts_qui_existent(self):
        page, _ = muet(pdf.page_html, self.preparer("{{diapo 1}} {{diapo 2}}"))
        cites = set(re.findall(r"\d-[\w-]+\.py", page))
        self.assertEqual({c[0] for c in cites}, set("1234567"))
        for documentation in [SKILL / "SKILL.md", RACINE / "README.md", *(SKILL / "references").glob("*.md")]:
            cites |= set(re.findall(r"[\w-]+\.py\b", documentation.read_text(encoding="utf-8")))
        existants = {f.name for dossier in (SKILL / "scripts", RACINE / "docs") for f in dossier.glob("*.py")}
        self.assertEqual(cites - existants, set())

    def test_documentation_a_jour(self):
        with mock.patch.object(sys, "path", [str(RACINE / "docs"), *sys.path]):
            generer = import_module("generer")
        # assertTrue : une page entière dans le message d'erreur serait illisible.
        self.assertTrue(generer.page() == generer.PAGE.read_text(encoding="utf-8"), "relancer docs/generer.py")

    def test_sources_dans_la_fiche_et_les_corrections(self):
        has = {"titre": "HAS, Titre & suite, 2023", "lien": "https://example.org/has"}
        points = [
            {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "ok", "sources": [{**has, "page": "p. 12"}]},
            {
                "t": 6,
                "type": "ecart",
                "origine": "2 fois",
                "decision": "ok",
                "sources": [{"titre": has["titre"]}, {"titre": "Collège X"}],
            },
        ]
        redige = "{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}"
        page, _ = muet(pdf.page_html, self.preparer(redige, "".join(json.dumps(x) + "\n" for x in points)))
        lien = '<a href="https://example.org/has">HAS, Titre &amp; suite, 2023</a>'
        self.assertIn(f"<dt>Sources consultées</dt><dd>{lien}<br>Collège X</dd>", page)
        self.assertIn(f"Source : {lien}, p. 12.", page)
        self.assertIn("2 sources citées, voir la fiche technique.", page)

    def test_pdf_protege(self):
        from pypdf import PasswordType, PdfReader, PdfWriter

        clair, protege = self.tmp / "a.pdf", self.tmp / "b.pdf"
        w = PdfWriter()
        w.add_blank_page(100, 100)
        w.write(str(clair))
        pdf.chiffrer(clair, protege, "été-42")
        r = PdfReader(str(protege))
        self.assertTrue(r.is_encrypted)
        self.assertEqual(r.decrypt("faux"), PasswordType.NOT_DECRYPTED)
        self.assertNotEqual(r.decrypt("été-42"), PasswordType.NOT_DECRYPTED)


class Ecoute(AvecTexte):
    """Page d'écoute humaine : ce que la personne écrit arrive au bon endroit, et rien d'autre ne change."""

    REDIGE = "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg.\n\n## Suite\n\n{{diapo 2}}\n"
    DOUTE = {
        "t": 30,
        "type": "doute",
        "sujet": "terme",
        "origine": "la suite",
        "recommandation": "Garder.",
        "sources": [{"titre": "HAS"}],
    }

    def setUp(self):
        super().setUp()
        self.d = self.preparer(self.REDIGE, json.dumps(self.DOUTE) + "\n", realise_par="Camille Exemple")
        (self.d / "travail" / "audio.m4a").write_bytes(bytes(range(100)))
        self.lot = self.d / "travail" / "lots" / "01.redige.md"

    def cours(self):
        return redaction.Cours(self.d)

    def lu(self):
        return self.lot.read_text(encoding="utf-8")

    def test_blocs_recolles_a_l_identique(self):
        for texte in (self.REDIGE, "{{diapo 1}}{{diapo 2}}", "avant\n{{diapo 1}}\n\n- a\n- b\n\n\n{{diapo 2}}\nfin"):
            commun.ecrire(self.lot, texte)
            parties = ecoute.morceaux(self.cours().lots[0])
            self.assertEqual("".join(parties), texte)
            for morceau in parties[::2]:
                self.assertEqual(ecoute.remplacer(morceau, morceau.strip()), morceau)

    def test_la_page_montre_textes_points_et_sources(self):
        une, deux = ecoute.donnees(self.cours())["diapos"]
        self.assertEqual((une["parties"], [b["texte"] for b in une["blocs"]]), (["Traitement"], ["On donne 5 mg."]))
        # Une diapo sans texte peut en recevoir.
        self.assertEqual((deux["parties"], [b["texte"] for b in deux["blocs"]]), (["Suite"], [""]))
        self.assertEqual([p["sources"] for p in deux["points"]], [[{"titre": "HAS"}]])
        self.assertEqual([p["recommandation"] for p in deux["points"]], ["Garder."])
        self.assertEqual(deux["segments"], [[30, 39, "Attention à la suite."]])

    def test_reprise_reporte_textes_reponses_et_mention(self):
        une, deux = ecoute.donnees(self.cours())["diapos"]
        for action in (
            {"bloc": une["blocs"][0]["id"], "texte": "On donne 50 mg.\r\n"},
            {"bloc": deux["blocs"][0]["id"], "texte": "🗣 La suite."},
            {"point": deux["points"][0]["id"], "reponse": "confirmé"},
            {"diapo": 1, "ecoutee": True},
            {"position": 12.5},
        ):
            ecoute.enregistrer(self.cours(), action)
        self.assertEqual(self.lu(), self.REDIGE)  # rien ne change avant la reprise
        self.assertEqual(ecoute.donnees(self.cours())["diapos"][0]["blocs"][0]["texte"], "On donne 50 mg.")
        _, sortie = muet(ecoute.reprendre, self.cours(), None)
        self.assertEqual(
            self.lu(),
            "## Traitement\n\n{{diapo 1}}\n\nOn donne 50 mg.\n\n## Suite\n\n{{diapo 2}}\n\n🗣 La suite.\n\n",
        )
        self.assertIn("On donne [-5-] {+50+} mg.", sortie)
        self.assertEqual([x["decision"] for x in self.cours().corrections()], ["confirmé"])
        mention = redaction.relecture_humaine(self.cours().infos)
        self.assertRegex(mention, "^Relecture humaine partielle du texte rédigé, par Camille Exemple, le ")
        self.assertRegex(mention, " : 1 partie sur 2$")
        # Relancer ne refait rien.
        _, sortie = muet(ecoute.reprendre, self.cours(), None)
        self.assertIn("TEXTES MODIFIÉS : 0", sortie)
        self.assertIn("PAS REPORTÉS : 0", sortie)

    def test_un_texte_change_entre_temps_n_est_pas_ecrase(self):
        bloc = ecoute.donnees(self.cours())["diapos"][0]["blocs"][0]["id"]
        ecoute.enregistrer(self.cours(), {"bloc": bloc, "texte": "On donne 50 mg."})
        commun.ecrire(self.lot, self.REDIGE.replace("5 mg", "7 mg"))
        _, sortie = muet(ecoute.reprendre, self.cours(), None)
        self.assertIn("7 mg", self.lu())
        self.assertIn("PAS REPORTÉS : 1", sortie)
        self.assertIn(bloc, ecoute.lire_etat(self.cours())["blocs"])
        # Sans diapo cochée, corriger ne suffit pas pour annoncer une relecture.
        self.assertIn("Mention dans les fichiers : Pas de relecture humaine", sortie)

    def test_ni_pdf_ni_livraison_tant_que_l_ecoute_n_est_pas_reportee(self):
        une, deux = ecoute.donnees(self.cours())["diapos"]
        ecoute.enregistrer(self.cours(), {"point": deux["points"][0]["id"], "reponse": "confirmé"})
        for refus in (lambda: pdf.page_html(self.d), lambda: livraison.livrer(self.d, self.tmp / "final")):
            with self.assertRaises(SystemExit) as e:
                muet(refus)
            self.assertIn("reprendre", str(e.exception))
        muet(ecoute.reprendre, self.cours(), None)
        page, _ = muet(pdf.page_html, self.d)
        # Répondre aux doutes n'est pas écouter le cours.
        self.assertIn("Pas de relecture humaine", page)
        livraison.livrer(self.d, self.tmp / "final")

    def test_page_des_doutes_seulement(self):
        self.assertFalse(ecoute.donnees(self.cours())["doutes"])
        self.assertTrue(ecoute.donnees(self.cours(), True)["doutes"])
        doutes.lever(self.cours(), {"1": "confirmé"})
        with self.assertRaises(SystemExit) as e:
            ecoute.ouvrir(self.cours(), False, True)
        self.assertIn("aucun point", str(e.exception))

    def test_actions_refusees(self):
        for action in (
            {"bloc": "01:2", "texte": "{{diapo 9}}"},
            {"bloc": "01:4", "texte": "## Titre"},
            {"bloc": "01:3", "texte": "marque"},
            {"bloc": "../01:2", "texte": "a"},
            {"bloc": "09:2", "texte": "a"},
            {"diapo": 9, "ecoutee": True},
            {"autre": 1},
        ):
            with self.assertRaises(ValueError, msg=action):
                ecoute.enregistrer(self.cours(), action)
        self.assertFalse((self.d / "travail" / "ecoute.json").exists())

    def test_serveur(self):
        serveur = ecoute.creer_serveur(self.cours())
        fil = threading.Thread(target=serveur.serve_forever)
        fil.start()
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)

        def demander(chemin, methode="GET", corps=None, **entetes):
            lien = HTTPConnection("127.0.0.1", serveur.server_port, timeout=10)
            lien.request(methode, chemin, corps, {k.replace("_", "-"): v for k, v in entetes.items()})
            r = lien.getresponse()
            lu = r.read()
            lien.close()
            return r.status, lu, r.headers

        sons = bytes(range(100))
        for plage, voulu in (("bytes=10-19", sons[10:20]), ("bytes=90-", sons[90:]), ("bytes=-5", sons[-5:])):
            code, lu, entetes = demander("/audio", Range=plage)
            self.assertEqual((code, lu), (206, voulu))
        self.assertEqual(entetes["Content-Range"], "bytes 95-99/100")
        self.assertEqual(demander("/audio")[:2], (200, sons))
        self.assertEqual(demander("/audio", Range="bytes=100-")[0], 416)
        for chemin in ("/", "/ecoute.css", "/ecoute.js", "/donnees"):
            self.assertEqual(demander(chemin)[0], 200, chemin)
        for chemin in ("/travail/infos.json", "/images/../travail/infos.json", "/%2e%2e/x"):
            self.assertEqual(demander(chemin)[0], 404, chemin)
        # Un autre site ne peut ni lire ni écrire.
        self.assertEqual(demander("/donnees", Host="exemple.org")[0], 403)
        json_ = {"Content_Type": "application/json"}
        self.assertEqual(demander("/enregistrer", "POST", '{"position": 1}', Content_Type="text/plain")[0], 403)
        self.assertEqual(
            demander("/enregistrer", "POST", '{"position": 1}', Origin="http://exemple.org", **json_)[0], 403
        )
        self.assertEqual(demander("/enregistrer", "POST", "{", **json_)[0], 400)
        self.assertFalse((self.d / "travail" / "ecoute.json").exists())
        # « J'ai fini » arrête le serveur.
        self.assertEqual(demander("/enregistrer", "POST", '{"fini": true}', **json_)[0], 200)
        fil.join(10)
        self.assertFalse(fil.is_alive())

    def test_sans_audio(self):
        (self.d / "travail" / "audio.m4a").unlink()
        with self.assertRaises(SystemExit) as e:
            muet(ecoute.ouvrir, self.cours(), False)
        self.assertIn("1-recuperer-video.py audio", str(e.exception))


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
        self.assertEqual([x["t"] for x in recuperer.recadrer(d, 100, 300)], [0, 30, 100])
        self.assertEqual(recuperer.recadrer(d), d)

    def test_segments_d_un_extrait(self):
        s = [[0, 213, 1000], [1000, 1300, 4000]]
        self.assertEqual(recuperer.recadrer_segments(s), (0, None, s))
        self.assertEqual(recuperer.recadrer_segments(s, 900, 200), (1112, 288, [[0, 1, 100], [100, 188, 200]]))
        self.assertIsNone(recuperer.recadrer_segments(s, 5000, 10))

    def test_sous_titres(self):
        vtt = (
            "WEBVTT\n\n1\n00:00:01.500 --> 00:00:04.000 align:start\n<v Prof>Bonjour &amp; bienvenue\n\n"
            "00:01:00.000 --> 00:01:02.000\nla suite\nici\n"
        )
        self.assertEqual(
            recuperer.lire_sous_titres(vtt), [seg(1.5, 4, "Bonjour & bienvenue"), seg(60, 62, "la suite ici")]
        )


class Depot(unittest.TestCase):
    FICHIERS = [
        f
        for f in RACINE.rglob("*")
        if f.is_file()
        and f.suffix in {".md", ".py", ".json", ".ps1", ".txt", ".toml", ".css", ".svg", ".html", ".js"}
        and not {".git", "essais"} & set(f.relative_to(RACINE).parts)
    ]

    def test_aucun_chemin_de_machine_et_fins_de_ligne_lf(self):
        for f in self.FICHIERS:
            contenu = f.read_bytes()
            self.assertNotIn(b"\r\n", contenu, f)
            self.assertIsNone(
                re.search(rb"[A-Z]:[\\/]+(Users|Git)[\\/]|/c/(Users|Git)/", contenu)
                if f != Path(__file__).resolve()
                else None,
                f,
            )

    def test_versions_egales(self):
        plugin = json.loads((RACINE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["version"], json.loads((SKILL / "credits.json").read_text(encoding="utf-8"))["version"])


if __name__ == "__main__":
    unittest.main()
