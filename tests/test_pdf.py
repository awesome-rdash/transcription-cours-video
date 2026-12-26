"""Tests du PDF : page composée, notice, fiche, refus, protection."""

import base64
import hashlib
import io
import json
import re
import unittest

from banc import RACINE, SKILL, AvecTexte, muet
from cours import creation
from cours.corrections import a_lever
from cours.dossier import Cours
from livraison.copie import livrer
from pdf.document import page_html
from pdf.images import balise
from pdf.impression import navigateur, paginer, produire
from pdf.pied import pied
from pdf.protection import chiffrer
from redaction.decisions import lever
from socle.fichiers import ecrire, ecrire_json, lire_json


class Documents(AvecTexte):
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
            muet(page_html, d)
        self.assertIn("2 doute(s) ou écart(s)", str(e.exception))
        with self.assertRaises(SystemExit):
            lever(Cours(d), {"1": "ok", "9": "?"})
        self.assertEqual([x["t"] for x in a_lever(Cours(d))], [5, 30])
        self.assertEqual(lever(Cours(d), {"1": "garder l'oral"}), 1)
        self.assertEqual(lever(Cours(d), {"1": "« la suite » confirmé à l'écoute"}), 0)
        # La marque ⚠ doit avoir quitté le texte.
        with self.assertRaises(SystemExit):
            muet(page_html, d)
        f = d / "travail" / "lots" / "01.redige.md"
        ecrire(f, f.read_text(encoding="utf-8").replace(" [⚠ à vérifier, 00:30]", ""))
        page, _ = muet(page_html, d)
        self.assertIn("2 incertitude(s)", page)
        self.assertIn("la suite » confirmé", page)

    def test_pdf_sans_les_champs_facultatifs(self):
        d = self.preparer("## Traitement\n\n{{diapo 1}}\n\n5 mg <b>\n\n{{diapo 2}}")
        page, _ = muet(page_html, d)
        for absent in ("None", "Semestre", "UE ", "Faites un don", "Ressource associée"):
            self.assertNotIn(absent, page)
        self.assertIn("Cours d&#x27;essai", page)
        self.assertIn("usage personnel, ne pas diffuser", page)
        self.assertNotIn("<dt>Mode</dt>", page)
        self.assertIn("<h3>Sources externes</h3><p>aucune</p>", page)

    def test_pdf_d_un_cours_recompose(self):
        extraits = [
            {"titre": "Un <autre>", "lien": "https://exemple.fr/1", "debut": 5400, "fin": 6000},
            {"titre": "Deux", "debut": 0, "fin": 60},
        ]
        page, _ = muet(page_html, self.preparer("{{diapo 1}}\n\n5 mg\n\n{{diapo 2}}", extraits=extraits))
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
            type="CM",
            numero="7",
            semestre="3",
            realise_par="Camille Exemple",
            date_acces="2026-12-01T09:05+01:00",
            resume_modele="Opus",
        )
        page, _ = muet(page_html, d)
        champs = (
            "<dd>CM 7 · Cours d&#x27;essai</dd>",
            "UE 2.11 · Pharmaco &amp; co",
            "Camille Exemple",
            "1er décembre 2026 à 9 h 05",
        )
        for present in (*champs, "<dt>Résumé écrit par</dt><dd>Opus</dd>"):
            self.assertIn(present, page)
        bloc = page.split("<h3>Source</h3>")[1].split("<h3>")[0]
        ordre = ["Cours", "Unité d'enseignement", "Période", "Accès", "Licence d'utilisation"]
        self.assertEqual([x for x in re.findall("<dt>(.*?)</dt>", bloc) if x in ordre], ordre)

    def test_relecture_humaine_ou_son_absence_ecrite_partout(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", relecture_modele="Opus")
        r = {"par": "Zoé & co", "date": "2026-12-01", "ecoutees": 1, "total": 2, "unite": "diapo"}
        for relecture, voulu in (
            (None, "Pas de relecture humaine"),
            (r, "Relecture humaine partielle du texte rédigé, par Zoé & co, le 1er décembre 2026 : 1 diapo sur 2"),
            ({**r, "ecoutees": 2}, "Relecture humaine du texte rédigé, par Zoé & co, le 1er décembre 2026"),
        ):
            creation.completer(d, {"relecture_humaine": relecture})
            page, _ = muet(page_html, d)
            # Notice, et bandeau de la fiche technique seulement si personne n'a relu.
            self.assertEqual(page.count(voulu.replace("&", "&amp;") + "."), 1 if relecture else 2)
            self.assertEqual(page.count('class="alerte"'), 0 if relecture else 1)
            bloc = "Zoé &amp; co<br>Le 1er décembre 2026" if relecture else "aucune"
            bloc += "<br>Partielle : 1 diapo sur 2" if relecture == r else ""
            self.assertIn(f"<dt>Relecture humaine</dt><dd>{bloc}</dd>", page)
            for nom in ("texte-redige.md", "resume.md", "corrections.md"):
                self.assertIn(f"- **Relecture** : {voulu}\n", (d / nom).read_text(encoding="utf-8"))
        self.assertNotIn("Pas de relecture humaine", page)
        self.assertNotIn("Relecture", (d / "transcription-brute.md").read_text(encoding="utf-8"))

    def test_encadres_et_icones(self):
        d = self.preparer(
            "{{diapo 1}}\n\n🗣 **Attention** : 5 mg, 2 fois.\n\n**❗ À retenir**, la dose.\n\n"
            "Une **attention** simple.\n\n**À savoir** : la dose.\n\n🗣 **Pas à savoir** : la marque.\n\n"
            "🗣 **Question** : pourquoi ?\n**Réponse** : voilà.\n\n{{diapo 2}}"
        )
        ecrire(d / "travail" / "lots" / "01.resume.md", "- ❗ 5 mg\n")
        page, _ = muet(page_html, d)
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

    def test_images_du_pdf(self):
        from PIL import Image, ImageDraw, ImageFont

        def attributs(nom, taille_du_texte=None, lignes=0):
            image = Image.new("RGBA", (1600, 1200), (0, 0, 0, 0))
            if taille_du_texte is None:  # photo : du bruit, aucun texte
                image = Image.effect_noise((1600, 1200), 80)
            trait = ImageDraw.Draw(image)
            for n in range(lignes):
                police = ImageFont.load_default(taille_du_texte)
                texte = "Insuffisance hépatique et rénale " * 5
                trait.text((80, 60 + 2 * n * taille_du_texte), texte, fill="black", font=police)
            chemin = self.tmp / nom
            image.save(chemin)
            avant = chemin.read_bytes()
            rendu = balise(chemin)
            self.assertEqual(chemin.read_bytes(), avant)
            jpeg = Image.open(io.BytesIO(base64.b64decode(re.search(r'base64,([^"]+)"', rendu)[1])))
            self.assertEqual(jpeg.format, "JPEG")
            return rendu, jpeg

        petit, jpeg = attributs("petit.png", 16, 30)
        self.assertIn('class="agrandie" style="width:178mm"', petit)
        self.assertEqual(jpeg.size, (1600, 1200))
        self.assertGreater(min(jpeg.getpixel((5, 5))), 250, "le fond transparent devient blanc")
        grand, jpeg = attributs("grand.png", 60, 6)
        self.assertIn('class="a-cote" style="width:100mm"', grand)
        self.assertEqual(jpeg.size, (1280, 960))
        self.assertIn('class="a-cote"', attributs("photo.png")[0])

        illisible = self.tmp / "a.png"
        ecrire(illisible, "x")
        self.assertEqual(balise(illisible), 'src="data:image/png;base64,eA=="')

    def test_seul_le_script_de_placement_s_execute(self):
        html, _ = muet(page_html, self.preparer("{{diapo 1}}\n\n{{diapo 2}}"))
        scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
        self.assertEqual(len(scripts), 1)
        empreinte = base64.b64encode(hashlib.sha256(scripts[0].encode()).digest()).decode()
        self.assertIn(f"script-src 'sha256-{empreinte}'\"", html)

    @unittest.skipUnless(navigateur(), "demande Chrome, Edge ou Chromium")
    def test_placement_autour_d_une_image(self):
        """À droite de l'image ce qui y tient ; à gauche, dessous, l'encadré qui laisserait un blanc sous elle."""
        import pypdfium2
        from PIL import Image

        d = self.preparer(
            "{{diapo 1}}\n\nDébut court.\n\n**Attention** : " + "un encadré très long " * 40 + "\n\n{{diapo 2}}"
        )
        fiche = lire_json(d / "travail" / "diapos.json")
        fiche[0]["image"] = "images/a.png"
        ecrire_json(d / "travail" / "diapos.json", fiche)
        (d / "images").mkdir(exist_ok=True)
        Image.new("RGB", (1600, 900), "navy").save(d / "images" / "a.png")
        html, _ = muet(page_html, d)
        self.assertTrue(produire(html, self.tmp / "essai.pdf", None))

        def gauche(texte):
            for page in pdf:
                lue = page.get_textpage()
                if trouve := lue.search(texte).get_next():
                    return lue.get_charbox(trouve[0])[0] * 25.4 / 72
            return self.fail(f"« {texte} » absent du PDF")

        pdf = pypdfium2.PdfDocument(self.tmp / "essai.pdf")
        self.addCleanup(pdf.close)
        self.assertGreater(gauche("Début court"), 100)
        self.assertLess(gauche("un encadré très long"), 60)

    def test_page_de_garde(self):
        def lire(redige, **infos):
            page, _ = muet(page_html, self.preparer(redige, **infos))
            return page.split('<div class="garde">')[1].split("<section")[0]

        relecture = {"par": "Zoé & co", "date": "2026-12-01", "ecoutees": 1, "total": 2, "unite": "diapo"}
        champs = {"type": "CM", "numero": "7", "ue_numero": "2.11", "semestre": "3", "annee_universitaire": "2025-2026"}
        texte = "## Doses & <b>\n\n{{diapo 1}}\n\n5 mg\n\n{{diapo 2}}"
        page = lire(texte, relecture_humaine=relecture, **champs)
        for present in (
            '<span class="seance">CM 7</span><span class="ue">UE 2.11</span>',
            "<span>Période</span><b>Semestre 3 / 2025-2026</b>",
            "rédigée par une IA, relue en partie par un humain (Zoé &amp; co).",
        ):
            self.assertIn(present, page)
        self.assertRegex(page, r'<li><a href="#texte-redige-[^"]+">Doses &amp; ')
        page = lire("{{diapo 1}}\n\n5 mg\n\n{{diapo 2}}", id="essai:nu")
        self.assertIn("sans relecture humaine. Version provisoire", page)
        for absent in ("Dans ce cours", "Période", "seance", "None"):
            self.assertNotIn(absent, page)

    def test_bas_de_page(self):
        def lire(**infos):
            contenu = re.search(r'content: "(.*?)"', pied(infos))[1]
            return re.sub(r"\\([0-9a-f]+) ", lambda m: chr(int(m[1], 16)), contenu)

        cours_complet = {"organisme": "Fac", "ue_numero": "2.11", "semestre": "3", "type": "CM", "numero": "7"}
        self.assertEqual(
            lire(titre="IEC", intervenant="Dr A", date_video="2024-11-18", **cours_complet),
            "Support par : Fac / Dr A / 2024\nS3 - UE 2.11 - CM 7 IEC",
        )
        self.assertEqual(lire(titre="IEC", type="CM", semestre="3"), "S3 - IEC")
        self.assertEqual(lire(titre="IEC", intervenant="A", auteurs_support=["B", "C"]), "Support par : B, C\nIEC")
        deux = [{"nom": "A", "statut": "Pr"}, {"nom": "B", "statut": "IDE"}]
        self.assertEqual(lire(titre="IEC", intervenants=deux), "Support par : Pr A, B (IDE)\nIEC")
        self.assertEqual(lire(titre="Vidéo"), "Vidéo")
        self.assertNotIn("</style>", pied({"titre": 'x"</style>'}))
        self.assertEqual(lire(titre='x"</style>'), 'x"</style>')

    def test_numeros_de_page_du_sommaire(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}")
        page, _ = muet(page_html, d)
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
            muet(page_html, d)
        lots = d / "travail" / "lots"
        ecrire(lots / "01.redige.md", redige.replace("5 mg", "🗣 **Doute** : 5 mg"))
        ecrire(lots / "01.resume.md", "- ❓ 5 mg\n")
        page, _ = muet(page_html, d)
        self.assertRegex(page, r'<p class="encadre doute"><svg.*?</svg>🗣 <strong>Doute</strong> : 5 mg')
        self.assertRegex(page, r"<li><svg.*?</svg> 5 mg")
        self.assertIn("sauf 1 doute(s) maintenu(s)", page)
        self.assertIn("Encadré Doute", (d / "texte-redige.md").read_text(encoding="utf-8"))

    def test_ecart_avec_une_source_signale_dans_le_pdf(self):
        point = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral", "ecart_source": True}
        point |= {"justification": "HAS : 10 mg.", "sources": [{"titre": "HAS, 2023"}]}
        ecart = "**Écart** : à l'oral, 5 mg.\nHAS, 2023 : 10 mg.  \nRetenu : 5 mg."
        redige = f"{{{{diapo 1}}}}\n\n5 mg, 2 fois.\n\n{ecart}\n\n{{{{diapo 2}}}}"
        d = self.preparer(redige, json.dumps(point) + "\n")
        page, _ = muet(page_html, d)
        lignes = r"<strong>Écart</strong> : à l'oral, 5 mg.<br>HAS, 2023 : 10 mg.<br>Retenu : 5 mg.</p>"
        self.assertRegex(page, r'<p class="encadre ecart"><svg.*?</svg>' + lignes)
        self.assertIn("Encadré Écart", (d / "texte-redige.md").read_text(encoding="utf-8"))

    def test_ni_pdf_ni_livraison_sans_relecture_complete(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", relecture_modele=None)
        for refus in (lambda: page_html(d), lambda: livrer(d, self.tmp / "final")):
            with self.assertRaises(SystemExit) as e:
                muet(refus)
            self.assertIn("relecture_modele", str(e.exception))
        self.assertFalse((self.tmp / "final").exists())

    def test_notice_selon_le_cours(self):
        d = self.preparer("{{diapo 1}}\n\n5 mg, 2 fois.\n\n{{diapo 2}}", relecture_modele="aucune")
        page, _ = muet(page_html, d)
        for present in ("Pas d'image de diapo", "Pas de relecture complète.", "Aucun point", "Origine : <span"):
            self.assertIn(present, page)
        self.assertNotIn("Dit à l'oral seulement", page)

        travail = d / "travail"
        ecrire(d / "images" / "a.png", "x")
        fiche = lire_json(travail / "diapos.json")
        fiche[0].update(image="images/a.png", support={"pris": "page", "fichier": "s.pdf", "page": 1})
        fiche[1]["image"] = "images/a.png"
        ecrire_json(travail / "diapos.json", fiche)
        ecrire_json(
            travail / "transcription.json",
            {"etat": "fini", "logiciel": "whisper 1", "modele": "turbo", "mots": 9, "calcul_s": 120},
        )
        points = [{"t": t, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral"} for t in (5, 6)]
        ecrire(travail / "lots" / "01.corrections.jsonl", "".join(json.dumps(p) + "\n" for p in points))
        creation.completer(d, {"relecture_modele": "Opus", "realise_par": "Camille Exemple"})
        page = re.sub(r"</?span[^>]*>", "", muet(page_html, d)[0])
        for present in (
            "2 diapos : 1 page du support et 1 capture de la vidéo.",
            "9 mots. 2 min de calcul. Logiciel : whisper 1, modèle turbo.",
            "Relecture complète par Opus.",
            "2 points tranchés par Camille Exemple.",
            "Dit à l'oral seulement",
        ):
            self.assertIn(present, page)

    def test_reperes_en_tete_du_texte_redige(self):
        page, _ = muet(page_html, self.preparer("{{diapo 1}}\n\n**5 mg**\n\n{{diapo 2}}"))
        self.assertIn('<h2 class="section">Texte rédigé</h2><div class="reperes">', page)
        self.assertEqual(page.count('class="reperes"'), 1)
        self.assertNotIn("Gras et encadrés", page, "la légende du fichier ferait double emploi")

    @unittest.skipUnless(navigateur(), "demande Chrome, Edge ou Chromium")
    def test_garde_fiche_et_notice_sur_une_page(self):
        import pypdfium2

        sources = [{"titre": f"Source numéro {n}, au titre assez long pour deux lignes"} for n in range(24)]
        point = {"t": 5, "type": "ecart", "origine": "5 mg", "decision": "garder l'oral", "sources": sources}
        parties = [f"## Partie {n} au titre assez long pour un plan\n\nTexte.\n\n" for n in range(25)]
        redige = f"{{{{diapo 1}}}}\n\n5 mg\n\n{''.join(parties)}{{{{diapo 2}}}}"
        titre = "Développement psychoaffectif de l'enfant et ses principaux troubles"
        d = self.preparer(redige, json.dumps(point) + "\n", titre=titre)
        html, _ = muet(page_html, d)
        self.assertTrue(produire(html, self.tmp / "essai.pdf", None))
        pdf = pypdfium2.PdfDocument(self.tmp / "essai.pdf")
        self.addCleanup(pdf.close)
        pages = [page.get_textpage().get_text_range() for page in pdf]
        self.assertIn("Partie 24", pages[0])
        self.assertIn("Version provisoire", pages[0])
        self.assertIn("Sommaire", pages[1])
        self.assertIn("Notice", pages[1])
        self.assertNotIn("Fiche technique", pages[1])
        self.assertIn("Traitement", pages[2])
        self.assertIn("Fiche technique", pages[3])
        self.assertIn("Texte rédigé", pages[4])
        self.assertIn("Notice : comment", pages[-1])

    def test_notice_cite_des_scripts_qui_existent(self):
        page, _ = muet(page_html, self.preparer("{{diapo 1}} {{diapo 2}}"))
        cites = set(re.findall(r"\d-[\w-]+\.py", page))
        self.assertEqual({c[0] for c in cites}, set("1234567"))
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
        page, _ = muet(page_html, self.preparer(redige, "".join(json.dumps(x) + "\n" for x in points)))
        lien = '<a href="https://example.org/has">HAS, Titre &amp; suite, 2023</a>'
        italique = '<a href="https://example.org/has">HAS, <i>Titre &amp; suite</i>, 2023</a>'
        self.assertIn("<h3>Sources externes</h3><ul><li>" + italique + "</li><li><i>Collège X</i></li></ul>", page)
        self.assertIn(f"Source : {lien}, p. 12.", page)
        self.assertIn("2 sources citées, voir la fiche technique.", page)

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
