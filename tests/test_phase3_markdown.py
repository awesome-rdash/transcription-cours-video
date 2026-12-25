"""Tests du texte mis en page dans le PDF : l'encadré Écart d'un point que personne n'a tranché, la deuxième écoute."""

import json
import re
import unittest

from banc import AvecTexte
from mise_en_forme.markdown_en_html import icone, rendre
from phase3.markdown.composer_cours_redige import cours_redige
from phase3.markdown.encadrer_points_ouverts import encadre, encadrer_points
from phase3.markdown.resumer_deuxieme_ecoute import MEME_CHOSE, resumer_ecoute

FIN = "Pas de décision humaine prise."


def point(**champs):
    vide = {"justification": None, "sources": [], "recommandation": None, "etat": "ouvert"}
    return {"t": 5, "type": "ecart", "entendu": "5 mg", **vide, **champs}


def diapo(texte, *points, paroles=()):
    return {"texte": texte, "points": list(points), "paroles": list(paroles)}


class Lignes(unittest.TestCase):
    def test_une_ligne_par_element(self):
        has = {"titre": "HAS, Titre, 2023", "page": "p. 12", "lien": "https://has.fr/a_(b)?x=1", "apport": "**10 mg**."}
        p = point(
            entendu="5 mg.",
            justification="Diapo 3 : 10 mg.\n\nAudio : net.",
            sources=[has, {"titre": "Collège"}],
            recommandation="Suivre la diapo.",
        )
        attendu = [
            "**Écart** : à l'oral : **5 mg**.",
            "Diapo 3 : 10 mg.",
            "Audio : net.",
            "[HAS, Titre, 2023](https://has.fr/a_%28b%29?x=1), p. 12 : **10 mg**.",
            "Collège.",
            "Conseil : Suivre la diapo.",
            FIN,
        ]
        self.assertEqual(encadre(p, "Écart").split("\n"), attendu)
        html, _ = rendre(encadre(p, "Écart"), None, "", {"Écart": "ecart"})
        self.assertEqual((html.count("<p "), html.count("<br>")), (1, len(attendu) - 1))
        self.assertIn(
            '<a href="https://has.fr/a_%28b%29?x=1">HAS, Titre, 2023</a>, p. 12 : <strong>10 mg</strong>.', html
        )

    def test_premiere_ligne(self):
        long = "un deux trois quatre cinq six sept huit neuf"
        for champs, attendu in (
            ({"type": "doute"}, "mal entendu : **5 mg**."),
            ({"entendu": long}, f"à l'oral : {long}."),
            ({"entendu": None}, "à l'oral : passage à 00:05."),
        ):
            self.assertEqual(encadre(point(**champs), "Écart").split("\n"), [f"**Écart** : {attendu}", FIN])

    def test_ce_qui_vient_des_donnees_reste_du_texte(self):
        pieges = ["- puce", "* étoile", "+ plus", "1. un", "2) deux", "# titre", "====", "---", "> cité", "| a | b |"]
        pieges += ["<script>x</script> & <b>", "2 * 3 * 4 _a_ `b`", "[lien](https://x.fr)", "**ouvert", "a\\*b"]
        p = point(
            entendu="a * b_c_ <i>",
            justification="\n".join(pieges),
            sources=[{"titre": "[T] *x*", "lien": "https://x.fr/a b"}],
        )
        html, plan = rendre("avant\n\n" + encadre(p, "Écart") + "\n\naprès", None, "", {"Écart": "ecart"})
        balises = re.findall(r"<(\w+)", html.replace(icone("ecart"), ""))
        self.assertEqual(
            (set(balises), balises.count("p"), balises.count("strong")), ({"p", "strong", "br", "a"}, 3, 2)
        )
        self.assertNotIn("<li>", plan)
        visible = re.sub(r"<[^>]+>", "", html.replace("<br>", "\n")).replace("&lt;", "<").replace("&gt;", ">")
        visible = visible.replace("&amp;", "&").replace("&#61;", "=")
        for piege in pieges:
            self.assertIn(f"\n{piege}\n", visible)
        self.assertIn("à l'oral : a * b_c_ <i>.", visible)
        self.assertIn("[T] *x*.", visible)


class DeuxiemeEcoute(unittest.TestCase):
    def test_la_meme_chose_ou_le_texte(self):
        for entendu, seconde, pareil in (
            ("86 % de mortalité", "à peu près 86 % de Mortalité.", True),
            ("la chirurgie est indispensable", "Et la chirurgie, elle est indispensable", False),
            ("86 % de mortalité", "96 % de mortalité", False),
            ("il ne boit plus", "il boit plus", False),
            ("5 mg", "15 mg", False),
            ("3,5 mg", "3 5 mg", False),
            ("> 5 mg", "5 mg", False),
            ("", "un mot", False),
        ):
            with self.subTest(entendu, seconde=seconde):
                rendu = resumer_ecoute(f"Relecture automatique (large-v3-turbo) : « {seconde} ».", entendu)
                self.assertEqual(rendu, MEME_CHOSE if pareil else f"🎧 Deuxième écoute : « {seconde} »")

    def test_ce_qui_n_est_pas_une_ecoute_ne_change_pas(self):
        for ligne in (
            "Diapo 3 : 10 mg.",
            "Relecture automatique (claude-opus-5-6) : phrase hachée ; « pas » ou « par ».",
        ):
            self.assertEqual(resumer_ecoute(ligne, "10 mg"), ligne)

    def test_dans_l_encadre_avec_son_icone(self):
        p = point(justification="Relecture automatique (x) : « 5 mg »", recommandation="Suivre la diapo.")
        lignes = encadre(p, "Écart").split("\n")
        self.assertEqual(lignes[1:3], [MEME_CHOSE, "Conseil : Suivre la diapo."])
        html, _ = rendre("\n".join(lignes), None, "", {"Écart": "ecart"})
        self.assertIn(f"<br>{icone('ecoute')} La deuxième écoute", html)


class Place(unittest.TestCase):
    def ordre(self, texte, *points, paroles=()):
        """Le texte rendu, chaque encadré réduit à « <ce qui a été entendu> »."""
        rendu = encadrer_points(diapo(texte, *points, paroles=paroles), "Écart")
        return re.sub(r"\*\*Écart\*\* : [^:]+ : \*\*(\w+)\*\*\.\n" + re.escape(FIN), r"<\1>", rendu).split("\n\n")

    def test_apres_le_paragraphe_qui_porte_la_marque(self):
        doute = point(type="doute", entendu="x")
        marque = "b [⚠ à vérifier, 00:05]"
        self.assertEqual(self.ordre(f"a\n\n{marque}\n\nc", doute), ["a", marque, "<x>", "c"])
        for bloc in ("- p\n- q", "    - sous-puce", "1. un", "🗣 **Écart** : déjà là\nRetenu : 5."):
            with self.subTest(bloc):
                self.assertEqual(self.ordre(f"{marque}\n\n{bloc}\n\nc", doute), [marque, bloc, "<x>", "c"])
        liste = f"- p\n- {marque}\n- q"
        self.assertEqual(self.ordre(f"{liste}\n\n- r\n\nc", doute), [liste, "- r", "<x>", "c"])

    def test_sans_marque_d_apres_la_minute(self):
        texte = "un deux trois\n\nquatre cinq six\n\nsept huit neuf"
        paroles = [[0, 9, "a b c"], [10, 19, "d e f"], [20, 29, "g h i"]]
        un, deux, trois = texte.split("\n\n")
        for t, attendu in (
            (5, [un, "<x>", deux, trois]),
            (12, [un, deux, "<x>", trois]),
            (25, [un, deux, trois, "<x>"]),
            (90, [un, deux, trois, "<x>"]),
        ):
            with self.subTest(t):
                self.assertEqual(self.ordre(texte, point(t=t, entendu="x"), paroles=paroles), attendu)
        # Le paragraphe voisin reprend les mots entendus : c'est de lui qu'il s'agit.
        self.assertEqual(
            self.ordre(texte, point(t=5, entendu="quatre"), paroles=paroles), [un, deux, "<quatre>", trois]
        )
        # Dit avant la première phrase connue, ou sans parole : à la fin.
        self.assertEqual(self.ordre(texte, point(entendu="x")), [un, deux, trois, "<x>"])
        self.assertEqual(
            self.ordre("## T\n\nun", point(t=1, entendu="x"), paroles=[[0, 9, "a"]]), ["## T", "un", "<x>"]
        )

    def test_plusieurs_points_dans_l_ordre_et_diapo_sans_texte(self):
        points = [point(t=9, entendu="b"), point(t=5, entendu="a"), point(entendu="c", etat="tranché")]
        self.assertEqual(self.ordre("", *points), ["<a>", "<b>"])
        self.assertEqual(self.ordre("un", *points), ["un", "<a>", "<b>"])
        self.assertEqual(self.ordre("un\n\n\n\ndeux", points[2]), ["un", "", "deux"])  # rien à dire : texte intact


class Documents(AvecTexte):
    def test_autant_d_encadres_que_de_points_ouverts(self):
        points = [
            {"t": 5, "type": "ecart", "origine": "5 mg"},
            {"t": 30, "type": "doute", "origine": "la suite"},
            {"t": 31, "type": "ecart", "origine": "la suite", "decision": "garder"},
        ]
        for n, decision in ((2, None), (0, "garder")):
            marque = "" if decision else " [⚠ à vérifier, 00:30]"
            lignes = "".join(json.dumps({"decision": decision, **p}) + "\n" for p in points)
            d = self.preparer(
                f"{{{{diapo 1}}}}\n\n5 mg, 2 fois.\n\n{{{{diapo 2}}}}\n\nSuite{marque}.", lignes, id=f"e:{n}"
            )
            page, markdown = self.page(d), cours_redige(self.pivot(d))
            self.assertEqual((page.count(FIN), page.count('class="encadre ecart"')), (n, n))
            self.assertEqual(markdown.count(FIN), n)
            self.assertEqual("Encadré Écart" in markdown, bool(n))
            self.assertNotIn(FIN, (d / "pivot.json").read_text(encoding="utf-8"))
