"""Tests des contrôles des lots rédigés, de leurs sources et de la liste des sources consultées."""

import json

from banc import AvecTexte, muet
from phase2b.controles.controler_longueurs import controler_longueurs
from phase2b.controles.controler_lots_rediges import controler
from phase2b.controles.controler_marque_orale import controler_oral
from phase2b.controles.controler_nombres import controler_nombres
from phase2b.pivot.assembler_pivot import assembler
from phase3.markdown.tableau_des_corrections import tableau_corrections
from socle.fichiers_de_donnees import ecrire_json
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.profil_de_regles import profil_du_cours

REDIGE = "{{diapo 1}}\n\nOn donne 5 mg, 2 fois.\n\n{{diapo 2}}"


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
        self.assertIn("01.resume.md. Le résumé s'écrit après la relecture complète.", str(e.exception))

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


class Apport(AvecTexte):
    def cours(self, *sources):
        point = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral", "ecart_source": False}
        point |= {"justification": "La diapo dit 10 mg.", "sources": list(sources)}
        return self.preparer(REDIGE, json.dumps(point) + "\n", id=f"essai:{len(str(sources))}")

    def test_un_titre_et_un_apport_court(self):
        for source, attendu in (
            ({"titre": "HAS, 2023", "apport": "a" * 400}, None),
            ({"titre": "HAS, 2023"}, None),  # cours fait avant ce champ
            ({"titre": "HAS, 2023", "apport": "a" * 401}, "« apport » de 401 caractères"),
            ({"apport": "10 mg"}, "source sans « titre »"),
        ):
            with self.subTest(source=source):
                ok, sortie = muet(controler, Cours(self.cours(source)))
                self.assertEqual(ok, attendu is None, sortie)
                self.assertIn(attendu or "À CORRIGER : 0", sortie)

    def test_du_pivot_aux_corrections(self):
        une = {"titre": "HAS, 2023", "page": "p. 12", "apport": "la dose est **10 mg**."}
        pivot = self.pivot(self.cours(une, {"titre": "Collège, 2022"}))
        self.assertNotIn("complements", pivot)
        points = [p for d in pivot["diapos"] for p in d["points"]] + pivot["corrections"]
        self.assertEqual([p["sources"] for p in points], [[une, {"titre": "Collège, 2022"}]] * len(points))
        self.assertTrue(points)
        ecrit = tableau_corrections(pivot["corrections"])
        self.assertIn("La diapo dit 10 mg.", ecrit)
        self.assertIn("HAS, 2023, p. 12 : la dose est **10 mg**", ecrit)


class Consultees(AvecTexte):
    BONNE = {"titre": "HAS, 2023", "origine": "liste du sujet", "points_cherches": 2, "points_trouves": 0}

    def test_une_liste_fausse_se_corrige_avant_l_assemblage(self):
        d = self.preparer(REDIGE)
        for liste, attendu in (
            ([], None),
            ([self.BONNE, {**self.BONNE, "origine": "réglages", "points_trouves": 2}], None),
            ({"HAS": 2}, "une liste d'objets"),
            ([{**self.BONNE, "titre": ""}], "source 1 : « titre »"),
            ([self.BONNE, {**self.BONNE, "titre": "D:/Livres/cardio.pdf"}], "source 2 : « titre »"),
            ([{**self.BONNE, "origine": "internet"}], "« origine » à choisir"),
            ([{**self.BONNE, "points_trouves": 3}], "« points_trouves » entre 0"),
            ([{**self.BONNE, "points_cherches": 0}], "« points_trouves » entre 0"),
            ([{**self.BONNE, "points_cherches": "2"}], "« points_trouves » entre 0"),
        ):
            with self.subTest(liste=liste):
                ecrire_json(d / "travail" / "sources-consultees.json", liste)
                ok, sortie = muet(controler, Cours(d))
                self.assertEqual(ok, attendu is None, sortie)
                self.assertIn(attendu or "À CORRIGER : 0", sortie)

    def test_le_pivot_distingue_pas_note_et_aucune(self):
        d = self.preparer(REDIGE)
        self.assertNotIn("sources_consultees", self.pivot(d)["verification"])
        for liste in ([], [self.BONNE]):
            ecrire_json(d / "travail" / "sources-consultees.json", liste)
            self.assertEqual(self.pivot(d)["verification"]["sources_consultees"], liste)
