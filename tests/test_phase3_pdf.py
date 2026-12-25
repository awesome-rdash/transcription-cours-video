"""Tests du PDF : page composée, notice, fiche, refus, protection."""

import json
import re

from banc import RACINE, SKILL, AvecTexte
from dossier_du_cours.fiche_du_cours import completer
from phase2c.noter_decisions import lever
from phase3.markdown.ecrire_fichiers_markdown import fichiers_markdown
from phase3.pdf.bas_de_page import pied
from phase3.pdf.imprimer_en_pdf import paginer
from phase3.pdf.proteger_par_mot_de_passe import chiffrer
from socle.fichiers_de_donnees import ecrire, ecrire_json, lire_json
from texte_de_travail.contenu_du_cours import Cours
from texte_de_travail.corrections_jsonl import a_lever


class Documents(AvecTexte):
    def test_le_pdf_est_provisoire_tant_qu_un_point_reste(self):
        corr = "".join(
            json.dumps(x) + "\n"
            for x in [
                {"t": 30, "type": "doute", "origine": "la suite"},
                {"t": 5, "type": "ecart", "origine": "5 mg"},
                {"t": 6, "type": "correction", "origine": "a"},
            ]
        )
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}\n\nSuite [⚠ à vérifier, 00:30].", corr)
        page = self.page(d)
        self.assertIn('<div class="centre"><div class="provisoire">Version provisoire</div>', page)
        bandeau = '<div class="provisoire"><b>Version provisoire</b> : 2 points à trancher.</div><div class="alerte">'
        self.assertIn(bandeau, page)
        self.assertIn(r"Version provisoire \2d  Cours d\27 essai", page)  # le bas de chaque page
        self.assertIn("dont 2 que personne n'a encore tranché(s)", page)
        self.assertIn("2 points encore à trancher.", page)
        self.assertEqual(page.count("Pas de décision humaine prise."), 2)
        with self.assertRaises(SystemExit):
            lever(Cours(d), {"1": "ok", "9": "?"})
        self.assertEqual([x["t"] for x in a_lever(Cours(d))], [5, 30])
        self.assertEqual(lever(Cours(d), {"1": "garder l'oral"}), 1)
        self.assertEqual(lever(Cours(d), {"1": "« la suite » confirmé à l'écoute"}), 0)
        # La marque ⚠ doit avoir quitté le texte.
        with self.assertRaises(SystemExit):
            self.page(d)
        f = d / "travail" / "lots" / "01.redige.md"
        ecrire(f, f.read_text(encoding="utf-8").replace(" [⚠ à vérifier, 00:30]", ""))
        page = self.page(d)
        self.assertIn("2 incertitude(s)", page)
        self.assertIn("la suite » confirmé", page)
        for absent in ("rovisoire</", "Version provisoire", "Pas de décision humaine", "encore à trancher"):
            self.assertNotIn(absent, page)

    def test_pdf_sans_les_champs_facultatifs(self):
        d = self.preparer("## Traitement\n\n{{diapo 1}}\n\n5 mg <b>\n\n{{diapo 2}}")
        page = self.page(d)
        for absent in ("None", "Semestre", "UE ", "Faites un don", "Ressource associée"):
            self.assertNotIn(absent, page)
        self.assertIn("Cours d&#x27;essai", page)
        self.assertIn("usage personnel, ne pas diffuser", page)
        self.assertNotIn("<dt>Mode</dt>", page)
        self.assertNotIn("<dt>Sources", page)  # niveau 1, aucune source : rien à dire

    def test_pdf_d_un_cours_recompose(self):
        extraits = [
            {"titre": "Un <autre>", "lien": "https://exemple.fr/1", "debut": 5400, "fin": 6000},
            {"titre": "Deux", "debut": 0, "fin": 60},
        ]
        page = self.page(self.preparer("{{diapo 1}}\n\n5 mg\n\n{{diapo 2}}", extraits=extraits))
        self.assertIn(
            '<a href="https://exemple.fr/1">Un &lt;autre&gt;</a>, de 1:30:00 à 1:40:00, ici à partir de 00:00'
            "<br>Deux, de 00:00 à 01:00, ici à partir de 10:00",
            page,
        )

    def test_pdf_avec_les_champs(self):
        d = self.preparer(
            "{{diapo 1}}\n\n{{diapo 2}}",
            ue_numero="2.11",
            ue_nom="Pharmaco & co",
            semestre="3",
            realise_par="Camille Exemple",
            date_acces="2026-12-01T09:05+01:00",
            resume_modele="Opus",
        )
        page = self.page(d)
        champs = ("UE 2.11 · Pharmaco &amp; co", "Camille Exemple", "1er décembre 2026 à 9 h 05")
        for present in (*champs, "<dt>Résumé écrit par</dt><dd>Opus</dd>"):
            self.assertIn(present, page)

    def test_relecture_humaine_ou_son_absence_ecrite_partout(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", relecture_modele="Opus")
        r = {"par": "Zoé & co", "date": "2026-12-01", "ecoutees": 1, "total": 2, "unite": "diapo"}
        for relecture, voulu in (
            (None, "Pas de relecture humaine"),
            (r, "Relecture humaine partielle du texte rédigé, par Zoé & co, le 1er décembre 2026 : 1 diapo sur 2"),
            ({**r, "ecoutees": 2}, "Relecture humaine du texte rédigé, par Zoé & co, le 1er décembre 2026"),
        ):
            completer(d, {"relecture_humaine": relecture})
            page = self.page(d)
            # Notice, et bandeau de la fiche technique seulement si personne n'a relu.
            self.assertEqual(page.count(voulu.replace("&", "&amp;") + "."), 1 if relecture else 2)
            self.assertEqual(page.count('class="alerte"'), 0 if relecture else 1)
            bloc = voulu.removeprefix("Relecture humaine ").replace("&", "&amp;") if relecture else "aucune"
            self.assertIn(f"<dt>Relecture humaine</dt><dd>{bloc}</dd>", page)
            for nom, contenu in fichiers_markdown(self.pivot(d)).items():
                self.assertIn(f"- **Relecture** : {voulu}\n", contenu, nom)
        self.assertNotIn("Pas de relecture humaine", page)
        self.assertNotIn("Relecture", (d / "transcription-brute.md").read_text(encoding="utf-8"))

    def test_encadres_et_icones(self):
        d = self.preparer(
            "{{diapo 1}}\n\n🗣 **Attention** : 5 mg, 2 fois.\n\n**❗ À retenir**, la dose.\n\n"
            "Une **attention** simple.\n\n**À savoir** : la dose.\n\n🗣 **Pas à savoir** : la marque.\n\n"
            "🗣 **Question** : pourquoi ?\n**Réponse** : voilà.\n\n{{diapo 2}}"
        )
        ecrire(d / "travail" / "lots" / "01.resume.md", "- ❗ 5 mg\n")
        page = self.page(d)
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
            contenu = re.search(r'content: "(.*?)"', pied(infos))[1]
            return re.sub(r"\\([0-9a-f]+) ", lambda m: chr(int(m[1], 16)), contenu)

        cours_complet = {"organisme": "Fac", "ue_numero": "2.11", "semestre": "3", "type": "CM", "numero": "7"}
        self.assertEqual(
            lire(titre="IEC", intervenants=[{"nom": "A", "statut": "Dr"}], date_video="2024-11-18", **cours_complet),
            "Support par : Fac / Dr A / 2024\nS3 - UE 2.11 - CM 7 IEC",
        )
        self.assertEqual(lire(titre="IEC", type="CM", semestre="3"), "S3 - IEC")
        self.assertEqual(
            lire(titre="IEC", intervenants=[{"nom": "A"}], auteurs_support=[{"nom": "B"}, {"nom": "C"}]),
            "Support par : B, C\nIEC",
        )
        deux = [{"nom": "A", "statut": "Pr"}, {"nom": "B", "statut": "IDE"}]
        self.assertEqual(lire(titre="IEC", intervenants=deux), "Support par : Pr A, B (IDE)\nIEC")
        self.assertEqual(lire(titre="Vidéo"), "Vidéo")
        self.assertNotIn("</style>", pied({"titre": 'x"</style>'}))
        self.assertEqual(lire(titre='x"</style>'), 'x"</style>')

    def test_numeros_de_page_du_sommaire(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}")
        page = self.page(d)
        numerotee = paginer(page, {"resume": 4, "notice": 9})
        self.assertIn('<a href="#resume"><b>Résumé</b><span class="page">4</span></a>', numerotee)
        self.assertIn('<a href="#notice"><b>Notice</b><span class="page">9</span></a>', numerotee)
        self.assertEqual(numerotee.count('class="page"'), 2)  # ancre sans page connue : lien laissé tel quel
        accent = '<section class="sommaire"><a href="#a-%C3%A9">x</a></section>'
        self.assertIn('x<span class="page">2</span>', paginer(accent, {"a-é": 2}))

    def test_doute_maintenu_signale_dans_le_pdf(self):
        ecart = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "doute maintenu : la diapo dit autre chose"}
        redige = "{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}"
        d = self.preparer(redige, json.dumps(ecart) + "\n")
        # Une décision « doute maintenu » sans encadré passerait inaperçue du lecteur.
        with self.assertRaises(SystemExit):
            self.page(d)
        lots = d / "travail" / "lots"
        ecrire(
            lots / "01.redige.md",
            f"{redige}\n\n**Écart** : à l'oral : **5 mg**.\nDoute maintenu : la diapo dit autre chose.\n",
        )
        ecrire(lots / "01.resume.md", "- ❓ 5 mg\n")
        page = self.page(d)
        self.assertRegex(
            page, r'<p class="encadre ecart"><svg.*?</svg><strong>Écart</strong> : .*?<br>Doute maintenu :'
        )
        self.assertRegex(page, r"<li><svg.*?</svg> 5 mg")
        self.assertIn("sauf 1 doute(s) maintenu(s)", page)
        self.assertIn("Encadré Écart", page)

    def test_ecart_avec_une_source_signale_dans_le_pdf(self):
        point = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral", "ecart_source": True}
        point |= {"justification": "HAS : 10 mg.", "sources": [{"titre": "HAS, 2023"}]}
        ecart = "**Écart** : à l'oral, 5 mg.\nHAS, 2023 : 10 mg.  \nRetenu : 5 mg."
        redige = f"{{{{diapo 1}}}}\n\n5 mg, 2 fois.\n\n{ecart}\n\n{{{{diapo 2}}}}"
        page = self.page(self.preparer(redige, json.dumps(point) + "\n"))
        lignes = r"<strong>Écart</strong> : à l'oral, 5 mg.<br>HAS, 2023 : 10 mg.<br>Retenu : 5 mg.</p>"
        self.assertRegex(page, r'<p class="encadre ecart"><svg.*?</svg>' + lignes)
        self.assertIn("Encadré Écart", page)

    def test_notice_selon_le_cours(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", relecture_modele="aucune")
        page = self.page(d)
        for present in ("Pas d'image de diapo", "Pas de relecture complète.", "Aucun point", "Origine : <span"):
            self.assertIn(present, page)
        self.assertNotIn("Dit à l'oral seulement", page)

        travail = d / "travail"
        ecrire(d / "images" / "a.png", "x")
        fiche = lire_json(d / "sources" / "diapos.json")
        fiche[0].update(image="images/a.png", support={"pris": "page", "fichier": "s.pdf", "page": 1})
        fiche[1]["image"] = "images/a.png"
        ecrire_json(d / "sources" / "diapos.json", fiche)
        ecrire_json(
            travail / "transcription.json",
            {"etat": "fini", "logiciel": "whisper 1", "modele": "turbo", "mots": 9, "calcul_s": 120},
        )
        points = [{"t": t, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral"} for t in (5, 6)]
        ecrire(travail / "lots" / "01.corrections.jsonl", "".join(json.dumps(p) + "\n" for p in points))
        completer(d, {"relecture_modele": "Opus", "realise_par": "Camille Exemple"})
        page = re.sub(r"</?span[^>]*>", "", self.page(d))
        for present in (
            "2 diapos : 1 page du support et 1 capture de la vidéo.",
            "9 mots. 2 min de calcul. Logiciel : whisper 1, modèle turbo.",
            "Relecture complète par Opus.",
            "2 points tranchés par Camille Exemple.",
            "Dit à l'oral seulement",
        ):
            self.assertIn(present, page)

    def test_notice_cite_des_scripts_qui_existent(self):
        page = self.page(self.preparer("{{diapo 1}} {{diapo 2}}"))
        cites = set(re.findall(r"\d[abc]?-[\w-]+\.py", page))
        self.assertEqual({c.partition("-")[0] for c in cites}, {"1", "2a", "2b", "2c", "3"})
        for documentation in [RACINE / "README.md", *SKILL.rglob("*.md")]:
            cites |= set(re.findall(r"[\w-]+\.py\b", documentation.read_text(encoding="utf-8")))
        existants = {f.name for dossier in (SKILL / "scripts", RACINE / "docs") for f in dossier.glob("*.py")}
        self.assertEqual(cites - existants, set())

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
        page = self.page(self.preparer(redige, "".join(json.dumps(x) + "\n" for x in points)))
        lien = '<a href="https://example.org/has">HAS, Titre &amp; suite, 2023</a>'
        # Cours d'avant la liste des sources consultées : le dire, et garder les sources citées.
        citees = f"<dt>Sources citées</dt><dd>{lien}<br>Collège X</dd>"
        self.assertIn("<dt>Sources consultées</dt><dd>non notées pour ce cours</dd>" + citees, page)
        self.assertIn(f"Source : {lien}, p. 12.", page)
        self.assertIn("2 sources citées, voir la fiche technique.", page)

    def test_sources_consultees_dans_la_fiche(self):
        has = {"titre": "HAS & suite, 2023", "origine": "liste du sujet", "points_cherches": 2, "points_trouves": 1}
        rien = {"titre": "Collège X", "origine": "réglages", "points_cherches": 3, "points_trouves": 0}
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", niveau=3)
        for liste, dit in (
            (None, "non notées pour ce cours"),
            ([], "aucune"),
            ([has, rien], "HAS &amp; suite, 2023<br>Collège X, rien trouvé"),
        ):
            if liste is not None:
                ecrire_json(d / "travail" / "sources-consultees.json", liste)
            page = self.page(d)
            self.assertIn(f"<dt>Sources consultées</dt><dd>{dit}</dd><dt>Sources citées</dt><dd>aucune</dd>", page)
        # Baisser le niveau n'efface pas ce qui a été fait.
        completer(d, {"niveau": 1})
        self.assertIn("Collège X, rien trouvé", self.page(d))

    def test_pdf_protege(self):
        from pypdf import PasswordType, PdfReader, PdfWriter

        clair, protege = self.tmp / "a.pdf", self.tmp / "b.pdf"
        w = PdfWriter()
        w.add_blank_page(100, 100)
        w.write(str(clair))
        chiffrer(clair, protege, "été-42")
        r = PdfReader(str(protege))
        self.assertTrue(r.is_encrypted)
        self.assertEqual(r.decrypt("faux"), PasswordType.NOT_DECRYPTED)
        self.assertNotEqual(r.decrypt("été-42"), PasswordType.NOT_DECRYPTED)
