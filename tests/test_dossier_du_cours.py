"""Tests du dossier d'un cours : rangement, registre, fiche, exports voulus, périmètre, pivot trop ancien."""

import os
import sys
from functools import partial
from importlib import import_module
from unittest import mock

from banc import SKILL, AvecDossier, AvecExport, muet
from dossier_du_cours import creer_cours, registre_des_cours
from dossier_du_cours.arborescence_du_cours import SANS_REGLE, place_du_cours
from dossier_du_cours.chemins_du_cours import Chemins, chemins_du_cours
from dossier_du_cours.dossier_des_regles import dossier_des_regles
from dossier_du_cours.exports_voulus import lire_exports, noter_exports, racine_des_exports, reponses_a_reprendre
from dossier_du_cours.fiche_du_cours import completer
from dossier_du_cours.niveau_de_relecture import niveau_du_cours
from dossier_du_cours.refuser_pivot_perime import refuser_pivot_perime
from phase2c.ecoute import avancement_des_ecoutes
from socle.chemins_du_skill import MAISON
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json

LIGNES = """
0-suivre-cours.py completer C
0-suivre-cours.py montrer C
1-lire-documents.py C {doc}
1-recuperer-video.py audio C {doc}
1-recuperer-video.py page C
1-recuperer-video.py sous-titres C {doc}
1-recuperer-video.py nettoyer C
1-analyser-support.py remplacer C {doc}
1-analyser-support.py page C 1
1-extraire-diapos.py horodatages C
1-extraire-diapos.py titrer C
3-exporter-dossier.py C
2a-repartir-cours.py apercu C
2a-repartir-cours.py confirmer C
2a-transcrire-audio.py tester C
2a-transcrire-audio.py lancer C
2b-reecouter-passages.py C
2a-decouper-lots.py C
2b-controler-lots.py controler C
2b-dater-paragraphes.py preparer C 01
2b-assembler-pivot.py C
2c-ecouter-cours.py ouvrir C
2c-ecouter-cours.py reprendre C
2c-trancher-doutes.py lister C
3-exporter-pdf.py C
""".strip().splitlines()


class Rangement(AvecDossier):
    def test_un_cours_neuf_a_sa_fiche_et_ses_trois_dossiers(self):
        d = self.creer(exports={"pdf": "oui"})
        noms = sorted(f.name for f in d.iterdir())
        self.assertEqual(noms, ["exports.json", "fiche.json", "images", "sources", "travail"])

    def test_des_personnes_en_texte_sont_refusees_sans_rien_creer(self):
        for faux in ("Dr Anne Martin", ["Dr Anne Martin"], [{"statut": "Dr"}], {"nom": "A"}):
            with self.subTest(faux), self.assertRaises(SystemExit) as e:
                self.creer(intervenants=faux)
            self.assertIn("une liste est attendue", str(e.exception))
        self.assertEqual(list(self.tmp.iterdir()), [])
        with self.assertRaises(SystemExit):
            completer(self.creer(), {"auteurs_support": ["A"]})


class PasMigre(AvecDossier):
    def ancien(self):
        """Le cours d'essai, tel qu'il était avant la migration."""
        d = self.creer()
        (d / "fiche.json").rename(d / "travail" / "infos.json")
        return d

    def refus(self, f, *a):
        with self.assertRaises(SystemExit) as e:
            muet(f, *a)
        return str(e.exception)

    def test_tous_les_scripts_refusent_un_ancien_dossier(self):
        d, doc = self.ancien(), self.tmp / "doc.txt"
        ecrire(doc, "x")
        # Aucun script qui prend un cours n'est oublié.
        cites = {ligne.split()[0] for ligne in LIGNES}
        tous = {f.name for f in (SKILL / "scripts").glob("*.py")}
        self.assertEqual(tous - cites, {"0-installer-environnement.py", "0-migrer-cours.py"} & tous)
        avant = sorted(d.rglob("*"))
        for ligne in LIGNES:
            script, *arguments = [str(d) if x == "C" else x.format(doc=doc) for x in ligne.split()]
            with (
                self.subTest(ligne),
                mock.patch.object(sys, "argv", [script, *arguments]),
                mock.patch.object(sys, "stdin", mock.Mock(read=lambda: "{}", isatty=lambda: False)),
            ):
                self.assertIn("ancien rangement", self.refus(import_module(script[:-3]).main))
        self.assertEqual(sorted(d.rglob("*")), avant)

    def test_une_migration_coupee_est_refusee(self):
        d = self.ancien()
        ecrire_json(d / "migration.json", {})
        self.assertIn("migration coupée", self.refus(chemins_du_cours, d))
        (d / "travail" / "infos.json").rename(d / "fiche.json")  # la fiche est là : la migration est finie
        self.assertEqual(chemins_du_cours(d).fiche, Chemins(d).fiche)

    def test_la_liste_refuse_au_lieu_de_dire_pas_fait(self):
        # « Pas fait » ferait créer un second dossier pour le même cours.
        d = self.ancien()
        videos = [{"id": "essai:1", "titre": "a"}]
        self.assertIn(
            "ancien rangement", self.refus(registre_des_cours.tableau, videos, lire_json(registre_des_cours.REGISTRE))
        )
        self.assertIn("ancien rangement", self.refus(self.creer))
        self.assertEqual(list(self.tmp.iterdir()), [d])

    def test_la_page_d_ecoute_le_laisse_de_cote(self):
        self.ancien()
        suivis, sortie = muet(avancement_des_ecoutes.tous_les_cours)
        self.assertEqual(suivis, [])
        self.assertIn("ancien rangement", sortie)


class Registre(AvecDossier):
    def test_vert_orange_rouge(self):
        # Les exports voulus ne comptent pas : un cours rédigé est fait.
        d = self.creer(id="youtube:aaaaaaaaaaa", exports={"pdf": "protégé"})
        videos = [
            {"titre": "Un", "lien": "https://youtu.be/aaaaaaaaaaa", "duree": 60},
            {"titre": "De|ux", "lien": "https://youtu.be/bbbbbbbbbbb"},
        ]

        def t():
            return registre_des_cours.tableau(videos, lire_json(registre_des_cours.REGISTRE, {}))

        self.assertIn("| 🟠 | 1 |", t())
        (d / "pivot.json").write_text("{}", encoding="utf-8")
        self.assertIn("| ✅ | 1 |", t())
        self.assertIn("| 🔴 | 2 | [De\\|ux]", t())

    def test_un_cours_deja_commence_est_repris(self):
        d = self.creer()
        self.assertEqual(creer_cours.creer(self.tmp, {"titre": "Autre nom", "id": "essai:1"}), (d, False))
        self.assertNotEqual(creer_cours.creer(self.tmp, {"titre": "Cours d'essai", "id": "essai:2"})[0], d)

    def test_profil_de_regles_par_defaut_ou_refuse_s_il_est_inconnu(self):
        d = self.creer()
        infos = d / "fiche.json"
        self.assertEqual(dossier_des_regles(lire_json(infos)).name, "cours-ifsi")
        avant = infos.read_bytes()
        for refus in (
            lambda: self.creer(id="essai:2", titre="Autre", profil="../scripts"),
            lambda: completer(d, {"profil": "inconnu"}),
        ):
            with self.assertRaises(SystemExit) as e:
                refus()
            self.assertRegex(str(e.exception), "Profils possibles : .*cours-ifsi")
        self.assertEqual((infos.read_bytes(), [x.name for x in self.tmp.iterdir()]), (avant, [d.name]))

    def test_niveau_de_relecture_1_a_3_et_3_par_defaut(self):
        d = self.creer()
        self.assertEqual(lire_json(d / "fiche.json")["niveau"], 3)
        with self.assertRaises(SystemExit):
            niveau_du_cours({})
        for n in (1, 2, 3):
            completer(d, {"niveau": n})
            self.assertEqual(lire_json(d / "fiche.json")["niveau"], n)
        for faux in (0, 4, "3", 2.0, True, None):
            for refuse in (
                partial(self.creer, id="essai:2", titre="Autre", niveau=faux),
                partial(completer, d, {"niveau": faux}),
            ):
                with self.subTest(faux), self.assertRaises(SystemExit) as e:
                    refuse()
                self.assertIn("Niveaux possibles : 1, 2 ou 3", str(e.exception))
        self.assertEqual([x.name for x in self.tmp.iterdir()], [d.name])
        self.assertEqual(lire_json(d / "fiche.json")["niveau"], 3)

    def test_identifiants(self):
        g = "01234567-89ab-cdef-0123-456789abcdef"
        self.assertEqual(
            registre_des_cours.identifiant(
                {"lien": f"https://x.hosted.panopto.com/Panopto/Pages/Viewer.aspx?id={g.upper()}&start=3"}
            ),
            "panopto:" + g,
        )
        self.assertEqual(
            registre_des_cours.identifiant({"lien": "https://www.youtube.com/watch?list=x&v=abcdefghijk"}),
            "youtube:abcdefghijk",
        )


class Voulus(AvecDossier):
    def test_les_reponses_ne_restent_pas_dans_les_informations(self):
        d = self.creer(exports={"pdf": "oui", "racine": "R"})
        self.assertNotIn("exports", lire_json(d / "fiche.json"))
        noter_exports(d, dossier="R/IFSI", livraisons=["L"])
        completer(d, {"exports": {"pdf": None}, "numero": "4"})
        voulus = {"pdf": None, "racine": "R", "dossier": "R/IFSI", "livraisons": ["L"]}
        self.assertEqual(lire_exports(d), voulus)
        # Un cours tiré d'une vidéo reprend les choix, pas l'endroit.
        self.assertEqual(reponses_a_reprendre(d), {"pdf": None, "racine": "R"})


class Perimetre(AvecDossier):
    def regler(self, *regles):
        ecrire_json(MAISON / "reglages.json", {"emplacements": list(regles)})
        self.addCleanup((MAISON / "reglages.json").unlink, missing_ok=True)

    def test_la_racine_n_est_jamais_devinee(self):
        with self.assertRaises(SystemExit) as e:
            racine_des_exports({}, {"perimetre": None})
        self.assertIn("demander à la personne", str(e.exception))
        self.regler({"perimetre": "IFSI", "exports": "A"}, {"perimetre": "PSE", "exports": "B"})
        self.assertEqual(racine_des_exports({}, {"perimetre": "PSE"}), "B")
        self.assertEqual(racine_des_exports({"racine": "C"}, {"perimetre": "PSE"}), "C")
        with self.assertRaises(SystemExit):  # deux règles : on ne choisit pas pour la personne
            racine_des_exports({}, {"perimetre": None})

    def test_le_perimetre_est_note_a_la_creation_ou_demande(self):
        def note(**infos):
            self.n = getattr(self, "n", 0) + 1
            return lire_json(self.creer(id=f"essai:{self.n}", **infos) / "fiche.json").get("perimetre")

        self.assertIsNone(note())
        self.regler({"perimetre": "IFSI"}, {"pour": "règle sans périmètre"})
        self.assertEqual((note(), note(perimetre="Conférences")), ("IFSI", "Conférences"))
        self.regler({"perimetre": "IFSI"}, {"perimetre": "PSE"})
        with self.assertRaises(SystemExit) as e:
            note()
        self.assertIn("périmètre à demander à la personne : IFSI, PSE", str(e.exception))
        self.assertEqual(note(perimetre="PSE"), "PSE")

    def test_un_cours_sans_perimetre_prend_la_seule_regle(self):
        infos = {"titre": "T", "semestre": "3"}
        self.assertEqual(place_du_cours(infos), {"perimetre": None, "arborescence": [{"dossier": "T", "fichier": "T"}]})
        regle = {
            "perimetre": "IFSI",
            "arborescence": [{"dossier": "S{semestre} {ue_nom}", "fichier": "S{semestre}"}, *SANS_REGLE],
        }
        self.regler(regle)
        semestre = {"dossier": "S3 Pharmaco", "fichier": "S3"}
        place = {"perimetre": "IFSI", "arborescence": [semestre, {"dossier": "T", "fichier": "T"}]}
        infos["ue_nom"] = "Pharmaco"
        self.assertEqual(place_du_cours(infos), place)
        self.regler(regle, {"perimetre": "PSE"})
        self.assertIsNone(place_du_cours(infos)["perimetre"])


class Relance(AvecExport):
    def test_completer_dit_que_le_pivot_ne_dit_plus_la_meme_chose(self):
        d = self.preparer(self.REDIGE)
        self.assertFalse(muet(completer, d, {"numero": "4"})[0])
        self.pivot(d)
        self.assertTrue(muet(completer, d, {"numero": "5"})[0])
        self.assertFalse(muet(completer, d, {"exports": {"pdf": "oui"}})[0])  # le pivot n'en sait rien


class Fraicheur(AvecExport):
    def setUp(self):
        super().setUp()
        self.d = self.cours()

    def vieillir(self):
        """Comme si l'assemblage datait d'hier : une écriture à la même seconde ne dirait rien."""
        for f in (self.d, *self.d.rglob("*")):
            os.utime(f, (1000, 1000))

    def test_un_changement_du_cours_arrete_l_export(self):
        ecoute = self.d / "travail" / "ecoute.json"
        lots, diapos = self.d / "travail" / "lots", self.d / "sources" / "diapos.json"
        for nom, changer in (
            ("01.redige.md", lambda: ecrire(lots / "01.redige.md", self.REDIGE + " Et plus.")),
            ("01.resume.md", lambda: ecrire(lots / "01.resume.md", "- autre\n")),
            ("01.corrections.jsonl", lambda: ecrire(lots / "01.corrections.jsonl", "")),
            ("fiche.json", lambda: completer(self.d, {"titre": "Autre titre"})),
            ("diapos.json", lambda: ecrire_json(diapos, lire_json(diapos))),
            ("sources-consultees.json", lambda: ecrire_json(self.d / "travail" / "sources-consultees.json", [])),
            ("ecoute.json", lambda: ecrire_json(ecoute, {"notes": {"1": "x"}})),
            ("ecoute.json", lambda: ecrire_json(ecoute, {"blocs": {"01:0": {}}})),
            ("ecoute.json", lambda: ecrire_json(ecoute, {"reponses": {"a": "confirmé"}})),
        ):
            with self.subTest(nom):
                self.vieillir()
                refuser_pivot_perime(self.d)
                changer()
                for options in ((), ("--definitif",)):
                    with self.assertRaises(SystemExit) as e:
                        self.exporter(self.d, *options)
                    self.assertIn(f"depuis son assemblage ({nom}) : relancer l'assemblage", str(e.exception))
                ecoute.unlink(missing_ok=True)
        self.pivot(self.d)
        self.exporter(self.d)

    def test_une_ecriture_qui_ne_change_pas_le_document_n_arrete_rien(self):
        travail = self.d / "travail"
        for changer in (
            lambda: ecrire_json(travail / "ecoute.json", {"ecoutees": [1], "position": 30, "blocs": {}, "notes": {}}),
            lambda: completer(self.d, {"exports": {"pdf": "oui"}}),
            lambda: completer(self.d, {"titre": lire_json(self.d / "fiche.json")["titre"]}),
            lambda: ecrire(travail / "retours.md", "x"),
            lambda: ecrire(travail / "lots" / "01.md", "x"),
        ):
            self.vieillir()
            changer()
            refuser_pivot_perime(self.d)
        self.exporter(self.d)

    def test_des_retours_connus_de_l_assemblage_s_exportent_en_provisoire(self):
        ecrire_json(self.d / "travail" / "ecoute.json", {"notes": {"1": "x"}})
        self.pivot(self.d)
        export, _ = self.exporter(self.d)
        (donnees,) = export.glob("* - Données du cours.json")
        self.assertEqual(lire_json(donnees)["etat"]["version"], "provisoire")
