"""Tests du dossier d'un cours : découpage en parties, registre, création."""

import unittest
from functools import partial

from banc import AvecDossier, seg
from cours import creation, registre
from cours.dossier import dossier_des_regles
from cours.parties import decouper
from dossier_du_cours.niveau_de_relecture import niveau_du_cours
from mise_en_forme.personnes_du_cours import intervenants, noms, personnes
from redaction.lots import en_lots
from socle.fichiers import lire_json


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


class Registre(AvecDossier):
    def test_vert_orange_rouge(self):
        # Les exports voulus ne comptent pas : un cours rédigé est fait.
        d = self.creer(id="youtube:aaaaaaaaaaa", exports={"pdf": "protégé"})
        videos = [
            {"titre": "Un", "lien": "https://youtu.be/aaaaaaaaaaa", "duree": 60},
            {"titre": "De|ux", "lien": "https://youtu.be/bbbbbbbbbbb"},
        ]

        def t():
            return registre.tableau(videos, lire_json(registre.REGISTRE, {}))

        self.assertIn("| 🟠 | 1 |", t())
        (d / "pivot.json").write_text("{}", encoding="utf-8")
        self.assertIn("| ✅ | 1 |", t())
        self.assertIn("| 🔴 | 2 | [De\\|ux]", t())

    def test_un_cours_deja_commence_est_repris(self):
        d = self.creer()
        self.assertEqual(creation.creer(self.tmp, {"titre": "Autre nom", "id": "essai:1"}), (d, False))
        self.assertNotEqual(creation.creer(self.tmp, {"titre": "Cours d'essai", "id": "essai:2"})[0], d)

    def test_profil_de_regles_par_defaut_ou_refuse_s_il_est_inconnu(self):
        d = self.creer()
        infos = d / "travail" / "infos.json"
        self.assertEqual(dossier_des_regles(lire_json(infos)).name, "cours-ifsi")
        avant = infos.read_bytes()
        for refus in (
            lambda: self.creer(id="essai:2", titre="Autre", profil="../scripts"),
            lambda: creation.completer(d, {"profil": "inconnu"}),
        ):
            with self.assertRaises(SystemExit) as e:
                refus()
            self.assertIn("Profils possibles : cours-ifsi", str(e.exception))
        self.assertEqual((infos.read_bytes(), [x.name for x in self.tmp.iterdir()]), (avant, [d.name]))

    def test_niveau_de_relecture_1_a_3_et_3_par_defaut(self):
        d = self.creer()
        self.assertEqual(lire_json(d / "travail" / "infos.json")["niveau"], 3)
        self.assertEqual(niveau_du_cours({}), 3)  # cours d'avant les niveaux
        for n in (1, 2, 3):
            creation.completer(d, {"niveau": n})
            self.assertEqual(lire_json(d / "travail" / "infos.json")["niveau"], n)
        for faux in (0, 4, "3", 2.0, True, None):
            for refuse in (
                partial(self.creer, id="essai:2", titre="Autre", niveau=faux),
                partial(creation.completer, d, {"niveau": faux}),
            ):
                with self.subTest(faux), self.assertRaises(SystemExit) as e:
                    refuse()
                self.assertIn("Niveaux possibles : 1, 2 ou 3", str(e.exception))
        self.assertEqual([x.name for x in self.tmp.iterdir()], [d.name])
        self.assertEqual(lire_json(d / "travail" / "infos.json")["niveau"], 3)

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
