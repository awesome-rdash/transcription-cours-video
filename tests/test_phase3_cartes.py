"""Tests de « Cours pour les cartes » : repères, points non tranchés, contrôles, et quand il n'est pas écrit."""

import json
import unittest

from banc import AvecExport, muet
from phase3.cartes.composer_cours_pour_cartes import cours_pour_cartes
from phase3.cartes.controler_cours_pour_cartes import controler
from phase3.cartes.noter_points_non_tranches import noter_point
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json
from test_phase3_diapos_exportees import diapo, page


def point(**champs):
    vide = {"justification": None, "sources": [], "recommandation": "Suivre la diapo.", "etat": "ouvert"}
    return {"t": 65, "type": "ecart", "sujet": "chiffre", "entendu": "5 mg", **vide, **champs}


def pivot(*diapos, **cours):
    return {
        "cours": {"titre": "Essai", **cours},
        "etat": {"version": "provisoire"},
        "diapos": list(diapos),
        "fichiers": {"support": ["sources/support/s.pdf"]},
    }


class Composition(unittest.TestCase):
    def corps(self, *diapos, pages=20):
        """Le fichier sans son en-tête, après ses contrôles."""
        p = pivot(*diapos)
        contenu = cours_pour_cartes(p, "s.pdf", pages)
        self.assertEqual(controler(contenu, p, pages), [])
        return contenu.partition("\n\n")[2]

    def test_un_cours_entier(self):
        diapos = [
            diapo(1, "avant", support=page(2, sure=False)),
            diapo(2, "🗣 un [⚠ à vérifier, 01:05]", ["1. Mortalité"], [point()], page(9)),
            diapo(3, "deux\n\n## 2. Cancer\n\ntrois", support=page(10, sure=False)),
            diapo(4, "", ["3. Sommaire"], support=page(11)),
            diapo(5, "quatre", support=page(12)),
        ]
        attendu = """## p. 9 — Début du cours

### Diapo 1 (01:00) : Dose
Page non sûre.
avant

## p. 9 — 1. Mortalité

### Diapo 2 (01:00) : Dose
🗣 un

[NON TRANCHÉ] Chiffre (01:05). Entendu : « 5 mg ».

### Diapo 3 (01:00) : Dose
Page non sûre.
deux

## p. 9 — 2. Cancer

### Diapo 3 (01:00) : Dose (suite)
Page non sûre.
trois

## p. 12 — 3. Sommaire

### Diapo 5 (01:00) : Dose
quatre
"""
        self.assertEqual(self.corps(*diapos), attendu)

    def test_un_point_suit_la_derniere_suite_et_garde_une_diapo_muette(self):
        corps = self.corps(
            diapo(1, "un\n\n## 1. A\n\ndeux", points=[point()], support=page(1)),
            diapo(2, "", points=[point(t=70)], support=page(2)),
        )
        self.assertLess(corps.index("(suite)"), corps.index("[NON TRANCHÉ]"))
        self.assertIn("### Diapo 2 (01:00) : Dose\n\n[NON TRANCHÉ] Chiffre (01:10).", corps)

    def test_une_partie_ouverte_des_le_debut_de_la_diapo_n_est_pas_une_suite(self):
        self.assertEqual(
            self.corps(diapo(1, "## 1. A\n\nun", support=page(3))), "## p. 3 — 1. A\n\n### Diapo 1 (01:00) : Dose\nun\n"
        )

    def test_aucune_page_sure(self):
        d = diapo(1, "un", ["1. A"], support=page(3, sure=False))
        self.assertEqual(self.corps(d), "## Page inconnue — 1. A\n\n### Diapo 1 (01:00) : Dose\nun\n")
        p = pivot(d)
        self.assertIn("« Page inconnue » : aucune page", cours_pour_cartes(p, "s.pdf", 5).splitlines()[4])

    def test_entete(self):
        gens = [{"nom": "Anne Martin", "statut": "Dr"}]
        p = pivot(diapo(1, support=page(1)), date_video="2025-11-05", intervenants=gens)
        lignes = cours_pour_cartes(p, "Support - X.pdf", 38).splitlines()
        self.assertEqual(
            lignes[0],
            "Cours : Essai. Texte rédigé de l'oral, version provisoire. Vidéo du 2025-11-05, Dr Anne Martin.",
        )
        self.assertIn("« Support - X.pdf » (38 pages), pas le numéro imprimé", lignes[1])
        self.assertEqual((lignes[4][:18], lignes[5]), ("« Page non sûre. »", ""))
        p = {**pivot(diapo(1)), "etat": {"version": "definitif"}}
        seule = cours_pour_cartes(p, "s.pdf", 1).splitlines()[0]
        self.assertEqual(seule, "Cours : Essai. Texte rédigé de l'oral, version définitive.")


class Points(unittest.TestCase):
    def test_les_deux_versions_sans_le_conseil_ni_la_relecture_ni_les_liens(self):
        source = {"titre": "HAS, 2023", "page": "p. 12", "lien": "https://has.fr", "apport": "10 mg."}
        justification = "Diapo 9 : « 18,9 millions ».\nRelecture automatique (x) : « 18 millions »"
        ligne = noter_point(point(entendu="18 millions", justification=justification, sources=[source]))
        self.assertEqual(
            ligne,
            "[NON TRANCHÉ] Chiffre (01:05). Entendu : « 18 millions ». Diapo 9 : « 18,9 millions ». "
            "Source : HAS, 2023, p. 12 : 10 mg.",
        )

    def test_un_doute(self):
        for champs, attendu in (
            ({"entendu": "DSLR"}, "Entendu : « DSLR ». Écoute incertaine."),
            ({"entendu": None}, "Écoute incertaine."),
            ({"entendu": "« a » ou b"}, "Entendu : « a » ou b. Écoute incertaine."),
        ):
            ligne = noter_point(point(type="doute", sujet="terme", **champs))
            self.assertEqual(ligne, f"[NON TRANCHÉ] Terme (01:05). {attendu}")


class Controles(unittest.TestCase):
    def test_chaque_defaut_est_vu(self):
        p = pivot(diapo(1, "un", points=[point()], support=page(1)), diapo(2, "deux", support=page(2)))
        bon = cours_pour_cartes(p, "s.pdf", 2)
        self.assertEqual(controler(bon, p, 2), [])
        for avant, apres, attendu in (
            ("## p. 2 — ", "## p. 2 - ", "repère illisible"),
            ("## p. 2 — ", "## p. 3 — ", "page absente du support"),
            ("deux", "deux\n=== x", "prise pour un repère"),
            ("deux", "autre", "texte perdu, diapo 2 : deux"),
            ("### Diapo 2", "### Diapo 3", "diapo 2 absente"),
            ("[NON TRANCHÉ] Chiffre", "Chiffre", "0 point(s) non tranché(s) sur 1"),
            ("deux", "deux\n⚠", "marque ou image restée"),
            ("deux", "deux\n![x](images/1.png)", "marque ou image restée"),
        ):
            with self.subTest(attendu):
                self.assertIn(attendu, " ; ".join(controler(bon.replace(avant, apres), p, 2)))


class Fichier(AvecExport):
    """Le fichier, dans le dossier d'export."""

    def pdf(self, chemin, pages=3):
        from pypdf import PdfWriter

        w = PdfWriter()
        for _ in range(pages):
            w.add_blank_page(100, 100)
        chemin.parent.mkdir(exist_ok=True)
        w.write(str(chemin))

    def cours_a_supports(self, *noms, cite="s.pdf", **infos):
        d = self.preparer(self.REDIGE, exports={"racine": str(self.tmp / "Exports")}, **infos)
        for nom in noms:
            self.pdf(d / "sources" / nom)
        une, deux = lire_json(d / "sources" / "diapos.json")
        ecrire(d / "images" / "1.png", "x")
        support = {"fichier": cite, "page": 2, "pris": "capture", "note": 0.95}
        ecrire_json(d / "sources" / "diapos.json", [{**une, "image": "images/1.png", "support": support}, deux])
        self.pivot(d)
        return d

    def cartes(self, d):
        export, sortie = self.exporter(d)
        return next((f.read_text(encoding="utf-8") for f in export.glob("* - Cours pour les cartes.md")), None), sortie

    def test_le_support_ou_un_document_nomme_support(self):
        for n, nom in enumerate(("support/s.pdf", "documents/Support - essai.pdf")):
            d = self.cours_a_supports(nom, cite=nom.partition("/")[2], id=f"e:{n}")
            contenu, sortie = self.cartes(d)
            self.assertIn("(3 pages)", contenu)
            self.assertIn("\n## p. 2 — 1. Traitement\n", contenu)
            self.assertNotIn("Pas de fichier pour les cartes", sortie)
            self.assertNotIn("http", contenu)

    def test_pas_de_fichier_faux_et_l_ancien_part(self):
        d = self.cours_a_supports("support/s.pdf")
        self.assertTrue(self.cartes(d)[0])
        support = d / "sources" / "support"
        for abimer, attendu in (
            (lambda: self.pdf(support / "s.pdf", 1), "page absente du support, qui en a 1"),
            (lambda: (support / "s.pdf").write_bytes(b"rien"), "s.pdf ne s'ouvre pas"),
            (lambda: self.pdf(support / "t.pdf"), "deux PDF de support"),
            (lambda: (support / "s.pdf").unlink(), "les pages viennent d'un autre fichier que t.pdf : s.pdf"),
            (lambda: (support / "t.pdf").unlink(), "pas de PDF du support"),
        ):
            with self.subTest(attendu):
                abimer()
                self.pivot(d)
                contenu, sortie = self.cartes(d)
                self.assertIsNone(contenu)
                self.assertIn(attendu, sortie)
        # Le reste de l'export se fait.
        self.assertTrue(list(self.exporter(d)[0].glob("* - Données du cours.json")))

    def test_un_cours_sans_diapo(self):
        d = self.preparer(self.REDIGE.replace("{{diapo 2}}\n\n", ""), exports={"racine": str(self.tmp / "Exports")})
        (d / "sources" / "diapos.json").unlink()
        self.pdf(d / "sources" / "support" / "s.pdf")
        self.pivot(d)
        contenu, _ = self.cartes(d)
        self.assertIn("## Page inconnue — 1. Traitement\n\n### Partie 1 (00:00)\nOn donne 5 mg", contenu)
        page = muet(self.page, d)[0]
        self.assertIn(">Passage 1 (00:00)</h3>", page)

    def test_memes_diapos_et_memes_numeros_que_le_pdf(self):
        d = self.cours_a_supports("support/s.pdf")
        points = [{"t": 30, "type": "doute", "origine": "la suite", "sujet": "terme"}]
        lots = d / "travail" / "lots"
        ecrire(lots / "01.corrections.jsonl", "".join(json.dumps(p) + "\n" for p in points))
        ecrire(lots / "01.redige.md", self.REDIGE.replace("🗣 Suite.", "🗣 Suite [⚠ à vérifier, 00:30]."))
        self.pivot(d)
        contenu, _ = self.cartes(d)
        page = self.page(d)
        self.assertIn("🗣 Suite.\n\n[NON TRANCHÉ] Terme (00:30). Entendu : « la suite ». Écoute incertaine.", contenu)
        for texte in ("Diapo 1, support p. 2 : Dose (00:00)", "Diapo 2 : Suite (00:25)", ">1. Traitement<"):
            self.assertIn(texte, page)
