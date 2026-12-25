"""Tests du support fourni : ses pages à la place des captures."""

import json

import numpy as np

from banc import AvecDossier, muet, seg
from phase1.diapos import (
    titrer_diapos,
)
from phase1.support import choisir_page_ou_capture, remplacer_captures
from phase2a.lots.decouper_en_lots import ecrire_lots
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json
from texte_de_travail.contenu_du_cours import Cours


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
        remplacer_captures.remplacer(d, [pdf_])
        self.assertEqual(etat(), attendu)
        self.assertEqual([largeur(n) for n in range(1, 6)], [1600, 1600, 640, 640, 1600])
        # Relancer repart des captures d'origine.
        remplacer_captures.remplacer(d, [pdf_])
        self.assertEqual(etat(), attendu)
        self.assertEqual(choisir_page_ou_capture.choisir(d, {3, 4}, "page"), [3])
        self.assertEqual(choisir_page_ou_capture.choisir(d, {1}, "capture"), [1])
        self.assertEqual((largeur(1), largeur(3)), (640, 1600))
        # Un fichier illisible ne touche à rien.
        avant = etat()
        (self.tmp / "abime.pdf").write_bytes(b"rien")
        with self.assertRaises(SystemExit):
            remplacer_captures.remplacer(d, [self.tmp / "abime.pdf"])
        self.assertEqual((etat(), largeur(1)), (avant, 640))
        # Titres, numéros décalés et lots suivent.
        titrer_diapos.titrer(d, {"1": "Titre", "2": "Dose B", "3": "Signes", "4": None, "5": "Dose A"})
        self.assertEqual(choisir_page_ou_capture.choisir(d, {4}, "capture"), [4])
        ecrire(d / "travail" / "segments.jsonl", json.dumps(seg(21, 25, "Sachet.")) + "\n")
        ecrire_json(d / "travail" / "transcription.json", {"etat": "fini", "modele": "faux"})
        muet(ecrire_lots, Cours(d), 1800)
        lot = (d / "travail" / "lots" / "01.md").read_text(encoding="utf-8")
        self.assertIn("support : support.pdf, page 3\n", lot)
        self.assertIn("page 2 (diffère", lot)
