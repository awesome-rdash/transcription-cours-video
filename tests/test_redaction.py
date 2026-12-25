"""Tests de la rédaction : contrôles des lots rédigés."""

import json

from banc import AvecTexte, muet
from phase3.markdown.ecrire_fichiers_markdown import fichiers_markdown
from redaction.assemblage import assembler
from redaction.controles.ensemble import controler
from redaction.controles.longueurs import controler_longueurs
from redaction.controles.nombres import controler_nombres
from redaction.controles.oral import controler_oral
from redaction.lots import ecrire_lots
from socle.fichiers import ecrire_json, lire_json
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.profil_de_regles import profil_du_cours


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
        encadre = "**Écart** : à l'oral : **5 mg**.\nHAS, Titre, 2023, p. 12 : **10 mg**.\nRetenu : **5 mg**.\n\n"
        point = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral"}
        point |= {"justification": "HAS : 10 mg.", "sources": [{"titre": "HAS, Titre, 2023", "page": "p. 12"}]}
        change = {**point, "ecart_source": True}
        faute, oubli = "fini(s) par ce qui est retenu", "source citée sans « ecart_source »"
        for texte, ligne, attendu in (
            (encadre, change, None),
            ("", change, faute),
            ("", {**point, "ecart_source": False}, None),
            (encadre, {**point, "ecart_source": False}, faute),
            ("", point, oubli),  # cours fait avant ce champ : signalé, sans bloquer
            ("", {**point, "decision": None}, None),
            ("", {**point, "sources": []}, None),
            (encadre + encadre, change, faute),
            (encadre.replace("Retenu : **5 mg**", "Pas de décision humaine prise"), change, faute),
            (encadre.replace("Titre, ", ""), change, "titre complet de la source absent"),
            (encadre.replace("10 mg", "50 mg"), change, "absents de la source : ['50']"),
            (encadre + "On donne 10 mg.\n\n", change, "absents de la source : ['10']"),
        ):
            with self.subTest(texte=texte, ligne=ligne):
                d = self.preparer(redige % texte, json.dumps(ligne) + "\n", id=f"essai:{texte}{ligne}")
                ok, sortie = muet(controler, Cours(d))
                self.assertEqual(ok, attendu != faute, sortie)
                self.assertIn(attendu or "À REGARDER : 0", sortie)

    def test_un_doute_maintenu_a_un_encadre_ecart_qui_le_dit(self):
        point = {"t": 5, "type": "doute", "origine": "5 mg", "decision": "doute maintenu : inaudible"}
        point |= {"sources": [{"titre": "HAS", "apport": "10 mg."}], "ecart_source": True}
        encadre = "**Écart** : mal entendu : **5 mg**.\nHAS : **10 mg**.\nDoute maintenu : inaudible.\n\n"
        un_de_trop = "1 encadré(s) **Écart** fini(s) par « Doute maintenu : » pour 0"
        for n, (texte, ligne, attendu) in enumerate(
            (
                (encadre, point, None),
                ("", point, "0 encadré(s) **Écart** fini(s) par « Doute maintenu : » pour 1"),
                (encadre, {**point, "decision": "garder l'oral", "ecart_source": False}, un_de_trop),
                (encadre.replace("Doute maintenu", "Retenu"), point, "1 encadré(s) **Écart** fini(s) par ce qui"),
                ("**Doute** : 5 mg.\n\n", point, "écrire un encadré **Écart**"),
                (encadre + "**Écart** : 5 mg.\nPas de décision humaine prise.\n\n", point, "les retirer du lot"),
            )
        ):
            with self.subTest(texte=texte, ligne=ligne):
                redige = f"{{{{diapo 1}}}}\n\n5 mg, 2 fois.\n\n{texte}{{{{diapo 2}}}}"
                ok, sortie = muet(controler, Cours(self.preparer(redige, json.dumps(ligne) + "\n", id=f"essai:{n}")))
                self.assertEqual(ok, attendu is None, sortie)
                self.assertIn(attendu or "À REGARDER : 0", sortie)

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
        ecrits = fichiers_markdown(self.pivot(d))
        self.assertIn("**Rédaction** : Sonnet\n", ecrits["texte"])
        self.assertIn("**Rédaction** : Opus\n", ecrits["resume"])
        # Modèle du résumé inconnu : aucun nom, surtout pas celui du texte.
        infos = d / "fiche.json"
        ecrire_json(infos, {**lire_json(infos), "resume_modele": None})
        self.assertNotIn("**Rédaction**", fichiers_markdown(self.pivot(d))["resume"])

    def test_ce_qui_manque_est_dit_en_tete_du_texte_et_du_resume(self):
        texte = "## Traitement\n\n{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}"
        for manques, attendu in ((["début coupé", "00:30 inaudible"], 1), ([], 0)):
            d = self.preparer(texte, id=f"essai:{attendu}", manques=manques)
            ecrits = fichiers_markdown(self.pivot(d))
            for lu in (ecrits["texte"], ecrits["resume"]):
                self.assertEqual(lu.count("- **Parties manquantes** : début coupé ; 00:30 inaudible\n"), attendu)
                self.assertEqual(lu.count("Parties manquantes"), attendu)

    def test_un_lot_redige_n_est_jamais_ecrase(self):
        d = self.preparer("{{diapo 1}} {{diapo 2}}")
        with self.assertRaises(SystemExit):
            muet(ecrire_lots, Cours(d), 100)

    def test_paragraphes_trop_longs_signales(self):
        long = "mot " * 61
        self.assertEqual(controler_longueurs("court\n\n- " + "a " * 40 + "\n    - " + "b " * 40, 60), [])
        self.assertIn("1 paragraphe(s)", controler_longueurs(f"court\n\n{long}", 60)[0])

    def test_nom_et_page_du_support_ne_sont_pas_des_nombres_du_cours(self):
        source = "## diapo 1 · 00:00 · Dose\nsupport : cours-2024.pdf, page 37\n[00:00] On donne 5 mg."
        self.assertEqual(controler_nombres("5 mg.", source, [], []), [])

    def test_marque_orale_sur_un_texte_affiche(self):
        fiche = [{"n": 1, "texte": "Effets indésirables :\nhypotension\nToux sèche"}, {"n": 2, "texte": None}]
        texte = (
            "{{diapo 1}}\n\nEffets :\n\n- 🗣 Hypotension\n- 🗣 Toux sèche, surtout nocturne et tenace\n\n"
            "🗣 **À savoir** : effets indésirables.\n\n{{diapo 2}}\n\n🗣 Hypotension."
        )
        problemes = controler_oral(texte, fiche, profil_du_cours({}).dits_par_nature, 0.6)
        self.assertEqual(len(problemes), 1)
        self.assertIn("diapo 1", problemes[0])
        self.assertIn("Hypotension", problemes[0])
