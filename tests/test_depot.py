"""Tests du dépôt : fins de ligne, chemins de machine, versions, documentation à jour, règles d'architecture."""

import ast
import json
import re
import sys
import unittest
from importlib import import_module
from pathlib import Path
from unittest import mock

from banc import RACINE, SKILL


class Depot(unittest.TestCase):
    FICHIERS = [
        f
        for f in RACINE.rglob("*")
        if f.is_file()
        and f.suffix in {".md", ".py", ".json", ".ps1", ".txt", ".toml", ".css", ".svg", ".html", ".js"}
        and not {".git", "essais"} & set(f.relative_to(RACINE).parts)
    ]

    def test_aucun_chemin_de_machine_et_fins_de_ligne_lf(self):
        for f in self.FICHIERS:
            contenu = f.read_bytes()
            self.assertNotIn(b"\r\n", contenu, f)
            self.assertIsNone(
                re.search(rb"[A-Z]:[\\/]+(Users|Git)[\\/]|/c/(Users|Git)/", contenu)
                if f != Path(__file__).resolve()
                else None,
                f,
            )

    def test_versions_egales(self):
        plugin = json.loads((RACINE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["version"], json.loads((SKILL / "credits.json").read_text(encoding="utf-8"))["version"])

    def test_documentation_a_jour(self):
        with mock.patch.object(sys, "path", [str(RACINE / "docs"), *sys.path]):
            generer = import_module("generer")
        # assertTrue : une page entière dans le message d'erreur serait illisible.
        self.assertTrue(generer.page() == generer.PAGE.read_text(encoding="utf-8"), "relancer docs/generer.py")


class Architecture(unittest.TestCase):
    """Les règles de conception/architecture.md. Un échec ici : corriger le rangement, pas le test."""

    SCRIPTS = SKILL / "scripts"
    INTERDITS = {"commun", "utils", "outils", "divers", "helpers"}
    # Lignes au plus, par sorte de fichier.
    ENTREE, MODULE, CONSIGNE, SOMMAIRE = 80, 200, 120, 100

    def lignes(self, f):
        return len(f.read_text(encoding="utf-8").splitlines())

    def modules(self):
        return [f for f in self.SCRIPTS.rglob("*.py") if f.name != "__init__.py"]

    def couche(self, f):
        """socle, cours, le nom du domaine, ou « entree » pour un script numéroté."""
        relatif = f.relative_to(self.SCRIPTS)
        return relatif.parts[0] if len(relatif.parts) > 1 else "entree"

    def importes(self, f, en_tete=False):
        """Premier nom de chaque module importé, où que ce soit dans le fichier, ou en tête seulement."""
        noms, arbre = set(), ast.parse(f.read_text(encoding="utf-8"))
        for n in arbre.body if en_tete else ast.walk(arbre):
            if isinstance(n, ast.Import):
                noms |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom) and not n.level:
                noms.add(n.module.split(".")[0])
        return noms

    def test_un_fichier_un_sujet_donc_pas_trop_long(self):
        trop = []
        for f in self.modules():
            limite = self.ENTREE if self.couche(f) == "entree" else self.MODULE
            if self.lignes(f) > limite:
                trop.append(f"{f.relative_to(SKILL)} : {self.lignes(f)} lignes, {limite} au plus")
        for f in SKILL.rglob("*.md"):
            limite = self.SOMMAIRE if f.name == "SKILL.md" else self.CONSIGNE
            if self.lignes(f) > limite:
                trop.append(f"{f.relative_to(SKILL)} : {self.lignes(f)} lignes, {limite} au plus")
        self.assertEqual(trop, [])

    def test_aucun_nom_fourre_tout(self):
        fautes = []
        for f in Depot.FICHIERS:
            parties = f.relative_to(RACINE).with_suffix("").parts
            if any(p.startswith(".") for p in parties):  # dossiers cachés : pas des fichiers du dépôt
                continue
            # Le nom du fichier, celui de ses dossiers, et chaque mot d'un nom composé (outils_pdf).
            if self.INTERDITS & {mot for p in parties for mot in re.split(r"[_-]", p.lower())}:
                fautes.append(f.relative_to(RACINE).as_posix())
        self.assertEqual(fautes, [])

    def test_scripts_a_la_racine_tous_numerotes(self):
        self.assertEqual([f.name for f in self.SCRIPTS.glob("*.py") if not re.match(r"\d-", f.name)], [])
        for dossier in self.SCRIPTS.rglob("*"):
            if dossier.is_dir() and dossier.name != "__pycache__":
                self.assertEqual((dossier / "__init__.py").read_text(encoding="utf-8"), "", dossier)

    def test_les_dependances_vont_dans_un_seul_sens(self):
        paquets = {d.name for d in self.SCRIPTS.iterdir() if d.is_dir() and d.name != "__pycache__"}
        domaines = paquets - {"socle", "cours"}
        fautes, vers = [], {d: set() for d in domaines}
        for f in self.modules():
            couche, importes = self.couche(f), self.importes(f)
            nom = f.relative_to(self.SCRIPTS).as_posix()
            # L'installation tourne avant que l'environnement existe : bibliothèque standard seulement.
            if couche in {"socle", "environnement"}:
                permis = set(sys.stdlib_module_names) | {"socle", couche}
                fautes += [f"{nom} importe {m}" for m in importes - permis]
            elif couche == "cours":
                fautes += [f"{nom} importe {m}" for m in importes & domaines]
            elif couche in domaines:
                vers[couche] |= importes & domaines - {couche}
            if "import_module" in f.read_text(encoding="utf-8"):
                fautes.append(f"{nom} : import_module sert à charger un point d'entrée, ce qui est interdit")

        def atteints(d, vus):
            for suivant in vers[d] - vus:
                vus.add(suivant)
                atteints(suivant, vus)
            return vus

        fautes += [f"cycle entre domaines autour de {d}" for d in sorted(domaines) if d in atteints(d, set())]
        self.assertEqual(fautes, [])

    def test_bibliotheques_installees_importees_dans_les_fonctions(self):
        permis = set(sys.stdlib_module_names) | {d.name for d in self.SCRIPTS.iterdir() if d.is_dir()}
        fautes = [
            f"{f.relative_to(self.SCRIPTS).as_posix()} importe {m} en tête"
            for f in self.modules()
            for m in self.importes(f, en_tete=True) - permis
        ]
        self.assertEqual(fautes, [])

    def test_chaque_point_d_entree_se_charge(self):
        # Les autres tests appellent les domaines : sans celui-ci, un import cassé dans un script passerait.
        for f in sorted(self.SCRIPTS.glob("[0-9]-*.py")):
            with self.subTest(f.name):
                self.assertTrue(callable(import_module(f.stem).main))

    def test_consignes_chemins_cites_et_fichiers_atteints(self):
        def cites(f):
            texte = f.read_text(encoding="utf-8")
            return set(re.findall(r"\b((?:etapes|references|assets|scripts|workflows)/[\w./-]*\w)", texte))

        consignes = {f.relative_to(SKILL).as_posix(): f for f in SKILL.rglob("*.md")}
        manquants = [f"{nom} cite {c}" for nom, f in consignes.items() for c in cites(f) if not (SKILL / c).exists()]
        for f in (SKILL / "workflows").glob("*.js"):
            manquants += [f"{f.name} cite {c}" for c in cites(f) if not (SKILL / c).exists()]
            if not any(f"workflows/{f.name}" in cites(e) for e in (SKILL / "etapes").glob("*.md")):
                manquants.append(f"aucune étape ne cite {f.name}")
        self.assertEqual(manquants, [])
        atteints, a_lire = {"SKILL.md"}, ["SKILL.md"]
        while a_lire:
            for c in cites(consignes[a_lire.pop()]):
                dans = [n for n in consignes if n == c or n.startswith(c.rstrip("/") + "/")]
                a_lire += [n for n in dans if n not in atteints]
                atteints |= set(dans)
        self.assertEqual(sorted(set(consignes) - atteints), [], "consignes que SKILL.md ne permet pas d'atteindre")

    def test_chaque_script_numerote_est_cite(self):
        scripts = {f.name for f in self.SCRIPTS.glob("[0-9]-*.py")}
        sommaire = set(re.findall(r"\d-[\w-]+\.py", (SKILL / "SKILL.md").read_text(encoding="utf-8")))
        self.assertEqual(scripts - sommaire, set(), "scripts absents du tableau de SKILL.md")
        consignes = "".join(f.read_text(encoding="utf-8") for f in SKILL.rglob("*.md"))
        self.assertEqual(
            set(re.findall(r"\d-[\w-]+\.py", consignes)) - scripts, set(), "scripts cités qui n'existent pas"
        )
        # La notice du PDF décrit les étapes 1 à 7, la documentation ajoute la préparation et la livraison.
        decrits = (self.SCRIPTS / "pdf" / "etapes.py").read_text(encoding="utf-8")
        decrits += (RACINE / "docs" / "textes.py").read_text(encoding="utf-8")
        self.assertEqual(scripts - set(re.findall(r"\d-[\w-]+\.py", decrits)), set(), "scripts absents de la notice")
