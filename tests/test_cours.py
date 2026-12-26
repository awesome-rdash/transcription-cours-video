"""Tests du dossier d'un cours : découpage en parties, registre, création."""

import unittest
from types import SimpleNamespace

from banc import AvecDossier, seg
from cours import creation, registre
from cours.duree import duree_du_cours
from cours.parties import decouper
from cours.personnes import intervenants, noms, personnes
from cours.reference import decouper as decouper_reference
from redaction.lots import en_lots
from socle.fichiers import ecrire_json, lire_json


class Personnes(unittest.TestCase):
    def test_plusieurs_personnes_avec_leur_statut(self):
        duo = [{"nom": "Paul Durand", "statut": "Dr"}, {"nom": "Léa Petit", "statut": "IDE"}, {"nom": "A"}]
        self.assertEqual(noms(intervenants({"intervenants": duo})), "Dr Paul Durand, Léa Petit (IDE), A")

    def test_anciens_cours_encore_lus(self):
        self.assertEqual(intervenants({"intervenant": "Dr Anne Martin"}), [{"nom": "Anne Martin", "statut": "Dr"}])
        self.assertEqual(
            personnes(["Pr. A", "Prune Dreyfus"]), [{"nom": "A", "statut": "Pr"}, {"nom": "Prune Dreyfus"}]
        )
        for vide in (None, "", [], [{"nom": ""}]):
            self.assertEqual(personnes(vide), [], vide)


class Decoupage(unittest.TestCase):
    D = [
        {"n": 1, "debut": 5, "titre": "A"},
        {"n": 2, "debut": 30, "titre": "B"},
        {"n": 3, "debut": 31, "titre": "C"},
        {"n": 4, "debut": 60, "titre": "D"},
    ]

    def test_chaque_passage_va_a_la_diapo_affichee_en_son_milieu(self):
        p = decouper([seg(0, 4), seg(6, 29), seg(28, 40), seg(58, 61), seg(59, 65)], self.D)
        self.assertEqual([len(s) for _, s in p], [2, 0, 2, 1])

    def test_aucun_passage_perdu_ni_double(self):
        segments = [seg(i, i + 1.5, f"m{i}") for i in range(0, 90)]
        p = decouper(segments, self.D)
        self.assertEqual([s for _, ss in p for s in ss], segments)
        lots = en_lots(p, 20)
        self.assertEqual([x for lot in lots for x in lot], p)

    def test_sans_diapo_des_parties_de_dix_minutes(self):
        p = decouper([seg(0, 10), seg(700, 710), seg(1300, 1310)], [])
        self.assertEqual([d["debut"] for d, _ in p], [0, 600, 1200])
        self.assertEqual([len(s) for _, s in p], [1, 1, 1])


class Duree(unittest.TestCase):
    def duree(self, *segments):
        return duree_du_cours(SimpleNamespace(segments=segments, infos={"duree": 6000}))

    def test_sans_les_blancs_ni_les_mots_isoles_autour(self):
        long = "mot " * 100
        self.assertEqual(self.duree(seg(1, 3), seg(450, 900, long), seg(1500, 2000, long), seg(2100, 2102)), 1550)

    def test_enregistrement_presque_muet(self):
        self.assertEqual(self.duree(seg(10, 12), seg(100, 110)), 100)

    def test_avant_la_transcription_celle_de_l_enregistrement(self):
        self.assertEqual(self.duree(), 6000)


class Registre(AvecDossier):
    def test_vert_orange_rouge(self):
        d = self.creer(id="youtube:aaaaaaaaaaa")
        videos = [
            {"titre": "Un", "lien": "https://youtu.be/aaaaaaaaaaa", "duree": 60},
            {"titre": "De|ux", "lien": "https://youtu.be/bbbbbbbbbbb"},
        ]

        def t():
            return registre.tableau(videos, lire_json(registre.REGISTRE, {}))

        self.assertIn("| 🟠 | 1 |", t())
        for f in registre.FICHIERS:
            (d / f).write_text("x", encoding="utf-8")
        self.assertIn("| ✅ | 1 |", t())
        self.assertIn("| 🔴 | 2 | [De\\|ux]", t())
        # Le PDF ne compte que s'il a été demandé.
        infos = d / "travail" / "infos.json"
        ecrire_json(infos, {**lire_json(infos), "pdf": "protégé"})
        self.assertIn("| 🟠 | 1 |", t())
        (d / "document.pdf").write_text("x", encoding="utf-8")
        self.assertIn("| ✅ | 1 |", t())
        (d / "resume.md").unlink()
        self.assertIn("| 🟠 | 1 |", t())

    def test_un_cours_deja_commence_est_repris(self):
        d = self.creer()
        self.assertEqual(creation.creer(self.tmp, {"titre": "Autre nom", "id": "essai:1"}), (d, False))
        self.assertNotEqual(creation.creer(self.tmp, {"titre": "Cours d'essai", "id": "essai:2"})[0], d)

    def test_identifiants(self):
        g = "01234567-89ab-cdef-0123-456789abcdef"
        self.assertEqual(
            registre.identifiant(
                {"lien": f"https://x.hosted.panopto.com/Panopto/Pages/Viewer.aspx?id={g.upper()}&start=3"}
            ),
            "panopto:" + g,
        )
        self.assertEqual(
            registre.identifiant({"lien": "https://www.youtube.com/watch?list=x&v=abcdefghijk"}), "youtube:abcdefghijk"
        )


class Reference(unittest.TestCase):
    def test_nom_du_document_repere(self):
        for marquee in (
            "HAS, [Grossesse et VIH], avril 2024",
            "ANSM, [T3 (liothyronine), résumé des caractéristiques du produit], 2026",
            "CNPM et CNET, [Thérapeutique : le bon usage du médicament], 6e édition, Med-Line, 2024",
            "FMC-HGE, L. Vuitton, [Détection de la dysplasie dans les MICI], POST'U 2025",
            "SF2H, SPILF, AFU, [Révision des recommandations], 2015",
            "Singer et al., [Definitions for Sepsis (Sepsis-3)], JAMA, 2016",
            "Collège de pneumologie, [item 209 BPCO], 2023",
            "Current Cardiology Reports, [MINOCA], 2023",
            "[RCP Albunorm 4 %], 2025",
            "[Collège X]",
        ):
            avant, document, apres = decouper_reference(marquee.replace("[", "").replace("]", ""))
            self.assertEqual(f"{avant}[{document}]{apres}", marquee)
