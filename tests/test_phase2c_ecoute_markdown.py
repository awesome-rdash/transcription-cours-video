"""Test de l'éditeur de la page d'écoute : ce qui est affiché redevient le texte du fichier, joué dans Node."""

import json
import shutil
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace

from banc import SKILL
from phase2c.ecoute.bloc_en_html import en_html

MODULE = (SKILL / "assets" / "2c-ecoute" / "html-en-markdown.js").as_uri()
SCRIPT = f"""
import {{ enMarkdown }} from "{MODULE}";
import fs from "fs";
const noeud = (n) => ({{ ...n, childNodes: n.childNodes.map(noeud), getAttribute: (nom) => n[nom] }});
console.log(JSON.stringify(JSON.parse(fs.readFileSync(0, "utf8")).map((n) => enMarkdown(noeud(n)))));
"""


class Arbre(HTMLParser):
    """Le HTML en objets, avec ce que html-en-markdown.js lit d'un élément de page."""

    def __init__(self, html):
        super().__init__()
        self.pile = [{"nodeName": "DIV", "childNodes": []}]
        self.feed(html)

    def ajouter(self, **noeud):
        self.pile[-1]["childNodes"].append({"childNodes": [], **noeud})

    def handle_starttag(self, tag, attrs):
        self.ajouter(nodeName=tag.upper(), href=dict(attrs).get("href"))
        if tag != "br":
            self.pile.append(self.pile[-1]["childNodes"][-1])

    def handle_startendtag(self, tag, attrs):
        self.ajouter(nodeName=tag.upper())

    def handle_endtag(self, tag):
        self.pile.pop()

    def handle_data(self, data):
        self.ajouter(nodeName="#text", data=data)


@unittest.skipUnless(shutil.which("node"), "Node absent")
class Markdown(unittest.TestCase):
    def convertir(self, *html):
        r = subprocess.run(
            ["node", "--input-type=module", "-e", SCRIPT],
            input=json.dumps([Arbre(h).pile[0] for h in html]),
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_aller_retour(self):
        textes = [
            "Un **mot** et *(inaudible)* : 5 < 6 & 7. 🗣 Dit à l'oral [⚠ à vérifier, 01:02].",
            "- une **puce** :\n    - sous-puce ;\n    - autre.",
            "1. un ;\n2. deux.",
            "**Important** : à retenir.",
            "**Question** : pourquoi ?\n**Réponse** : parce que.",
            "Voir [la HAS](https://www.has-sante.fr).",
        ]
        c = SimpleNamespace(dossier=Path(), infos={})
        self.assertEqual(self.convertir(*(en_html(c, t) for t in textes)), textes)

    def test_ce_que_le_navigateur_ecrit(self):
        """Entrée, gras, liste et champ vidé, tels que Chrome les pose."""
        cas = {
            "<p>un </p><p><br></p><p>deux</p>": "un\n\ndeux",
            "<ul><li>a</li><li><b>b </b>c</li></ul>": "- a\n- **b** c",
            "<p><strong>a<b>b</b></strong><b>c</b></p>": "**abc**",
            "<ul><li>a</li><ul><li>b</li></ul></ul>": "- a\n    - b",
            "<ul><li><br></li></ul>": "",
        }
        self.assertEqual(self.convertir(*cas), list(cas.values()))


if __name__ == "__main__":
    unittest.main()
