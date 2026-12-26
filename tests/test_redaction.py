"""Tests de la rédaction : contrôles des lots rédigés."""

import json

from banc import SKILL, AvecTexte, muet
from cours.creation import completer
from cours.dossier import Cours
from cours.manques import manques
from redaction.assemblage import assembler
from redaction.controles.ensemble import controler
from redaction.controles.longueurs import controler_longueurs
from redaction.controles.nombres import controler_nombres
from redaction.controles.oral import controler_oral
from redaction.lots import ecrire_lots
from socle.fichiers import ecrire_json, lire_json


class Controles(AvecTexte):
    def test_controle_voit_une_dose_inventee_et_une_diapo_oubliee(self):
        ok, sortie = muet(controler, Cours(self.preparer("{{diapo 1}}\n\nOn donne 50 mg.")))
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
        ok, sortie = muet(controler, Cours(d))
        self.assertTrue(ok, sortie)
        self.assertIn("À REGARDER : 0", sortie)

    def test_encadre_ecart_quand_la_source_change_un_fait(self):
        redige = "{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n%s{{diapo 2}}"
        encadre = "**Écart** : à l'oral, 5 mg.\nHAS, 2023, p. 12 : 10 mg. Retenu : 5 mg.\n\n"
        point = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral"}
        point |= {"justification": "HAS : 10 mg.", "sources": [{"titre": "HAS, Titre, 2023", "page": "p. 12"}]}
        change = {**point, "ecart_source": True}
        faute, oubli = "encadré(s) **Écart**", "source citée sans « ecart_source »"
        for texte, ligne, attendu in (
            (encadre, change, None),
            ("", change, faute),
            ("", {**point, "ecart_source": False}, None),
            (encadre, {**point, "ecart_source": False}, faute),
            ("", point, oubli),  # cours fait avant ce champ : signalé, sans bloquer
            ("", {**point, "decision": None}, None),
            ("", {**point, "sources": []}, None),
            (encadre.replace("10 mg", "50 mg"), change, "absents de la source : ['50']"),
            (encadre + "On donne 10 mg.\n\n", change, "absents de la source : ['10']"),
        ):
            with self.subTest(texte=texte, ligne=ligne):
                d = self.preparer(redige % texte, json.dumps(ligne) + "\n", id=f"essai:{texte}{ligne}")
                ok, sortie = muet(controler, Cours(d))
                self.assertEqual(ok, attendu != faute, sortie)
                self.assertIn(attendu or "À REGARDER : 0", sortie)

    def test_un_doute_maintenu_n_a_pas_d_encadre_ecart(self):
        point = {"t": 5, "type": "doute", "origine": "5 mg", "decision": "doute maintenu : inaudible"}
        point |= {"sources": [{"titre": "HAS"}], "ecart_source": True}
        redige = "{{diapo 1}}\n\n**Doute** : 5 mg, 2 fois.\n\n{{diapo 2}}"
        ok, sortie = muet(controler, Cours(self.preparer(redige, json.dumps(point) + "\n")))
        self.assertTrue(ok, sortie)

    def test_le_resume_s_ecrit_apres_la_relecture(self):
        d = self.preparer("## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}")
        (d / "travail" / "lots" / "01.resume.md").unlink()
        # Le contrôle tourne avant que le résumé existe ; l'assemblage l'attend.
        self.assertTrue(muet(controler, Cours(d))[0])
        with self.assertRaises(SystemExit) as e:
            muet(assembler, Cours(d))
        self.assertIn("01.resume.md. Le résumé s'écrit après la relecture (étape 5c).", str(e.exception))

    def test_chaque_fichier_nomme_le_modele_qui_l_a_ecrit(self):
        texte = "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}"
        d = self.preparer(texte, redaction_modele="Sonnet", resume_modele="Opus")
        muet(assembler, Cours(d))
        self.assertIn("**Rédaction** : Sonnet\n", (d / "texte-redige.md").read_text(encoding="utf-8"))
        self.assertIn("**Rédaction** : Opus\n", (d / "resume.md").read_text(encoding="utf-8"))
        # Modèle du résumé inconnu : aucun nom, surtout pas celui du texte.
        infos = d / "travail" / "infos.json"
        ecrire_json(infos, {**lire_json(infos), "resume_modele": None})
        muet(assembler, Cours(d))
        self.assertNotIn("**Rédaction**", (d / "resume.md").read_text(encoding="utf-8"))

    def test_ce_qui_manque_est_dit_en_tete_du_texte_et_du_resume(self):
        texte = "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}"
        for notes, attendu in ((["début coupé", "00:30 inaudible"], 1), ([], 0)):
            d = self.preparer(texte, id=f"essai:{attendu}", manques=notes)
            muet(assembler, Cours(d))
            for nom in ("texte-redige.md", "resume.md"):
                lu = (d / nom).read_text(encoding="utf-8")
                self.assertEqual(lu.count("- **Parties manquantes** : début coupé ; 00:30 inaudible\n"), attendu)
                self.assertEqual(lu.count("Parties manquantes"), attendu)

    def test_question_ou_mot_inaudible_sans_les_heures(self):
        coupure = "L'enregistrement s'arrête à 05:00, pendant la diapo 6"
        for note, voulue in (
            ("18:39 : un mot de la patiente non compris.", "Un mot de la patiente non compris"),
            ("Questions de la salle inaudibles : 17:04, 34:46, 1:01:43.", "Questions de la salle inaudibles"),
            ("Questions non audibles (vers 42:01-42:17 et 47:06)", "Questions non audibles"),
            ("Deux questions inaudibles, vers 39:35 et 40:40 ; lues.", "Deux questions inaudibles ; lues"),
            (coupure, coupure),
        ):
            self.assertEqual(manques({"manques": [note]}), voulue)

    def test_fiche_technique_sans_rien_de_prive(self):
        s = {"titre": "HAS, 2023", "lien": "https://has.fr"}
        points = [
            {"t": 5, "type": "correction", "sources": [{"titre": "HAS, 2023"}]},
            {"t": 6, "type": "doute", "decision": "doute maintenu", "sources": [s]},
        ]
        d = self.preparer(
            "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}",
            "".join(json.dumps(p) + "\n" for p in points),
            fichier="D:/chemin-prive/cours.mp4",
            accord="aucun",
            logo="D:/chemin-prive/logo.png",
            ressource="",
        )
        muet(assembler, Cours(d))
        fiche = lire_json(d / "fiche-technique.json")
        self.assertEqual(fiche["outil"]["version"], lire_json(SKILL / "credits.json")["version"])
        self.assertEqual(fiche["cours"]["fichier"], "cours.mp4")
        self.assertFalse({"accord", "logo", "ressource"} & set(fiche["cours"]))
        self.assertNotIn("chemin-prive", json.dumps(fiche))
        self.assertEqual(fiche["transcription"], {"modele": "faux"})
        self.assertEqual(fiche["redaction"], {"relecture_modele": "Opus"})
        self.assertEqual(
            fiche["verification"],
            {"corrections": 1, "doutes": 1, "ecarts": 0, "doutes_maintenus": 1, "sources": [s]},
        )

    def test_une_information_corrigee_garde_la_version_du_texte(self):
        d = self.preparer("## T\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}")
        muet(assembler, Cours(d))
        fiche = d / "fiche-technique.json"
        ecrire_json(fiche, {**lire_json(fiche), "date": "2026-01-01", "outil": {"version": "0.1.0"}})
        completer(d, {"numero": "4"})
        lue = lire_json(fiche)
        self.assertEqual((lue["cours"]["numero"], lue["date"], lue["outil"]), ("4", "2026-01-01", {"version": "0.1.0"}))

    def test_un_lot_redige_n_est_jamais_ecrase(self):
        d = self.preparer("{{diapo 1}} {{diapo 2}}")
        with self.assertRaises(SystemExit):
            muet(ecrire_lots, Cours(d), 100)

    def test_paragraphes_trop_longs_signales(self):
        long = "mot " * 61
        self.assertEqual(controler_longueurs("court\n\n- " + "a " * 40 + "\n    - " + "b " * 40), [])
        self.assertIn("1 paragraphe(s)", controler_longueurs(f"court\n\n{long}")[0])

    def test_nom_et_page_du_support_ne_sont_pas_des_nombres_du_cours(self):
        source = "## diapo 1 · 00:00 · Dose\nsupport : cours-2024.pdf, page 37\n[00:00] On donne 5 mg."
        self.assertEqual(controler_nombres("5 mg.", source, [], []), [])

    def test_marque_orale_sur_un_texte_affiche(self):
        fiche = [{"n": 1, "texte": "Effets indésirables :\nhypotension\nToux sèche"}, {"n": 2, "texte": None}]
        texte = (
            "{{diapo 1}}\n\nEffets :\n\n- 🗣 Hypotension\n- 🗣 Toux sèche, surtout nocturne et tenace\n\n"
            "🗣 **À savoir** : effets indésirables.\n\n{{diapo 2}}\n\n🗣 Hypotension."
        )
        problemes = controler_oral(texte, fiche)
        self.assertEqual(len(problemes), 1)
        self.assertIn("diapo 1", problemes[0])
        self.assertIn("Hypotension", problemes[0])
