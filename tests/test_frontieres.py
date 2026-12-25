"""Tests du rangement en trois phases : ce qu'un fichier du skill importe ou cite, et comment il se nomme.

Un échec ici : corriger le rangement, pas le test. Une seule exception, celle de la migration des anciens cours.
"""

import ast
import json
import re
import sys
import unittest
from collections import Counter
from graphlib import TopologicalSorter

from banc import SKILL
from phase3.dossier.nommer_fichiers_export import TYPES

SCRIPTS = SKILL / "scripts"
ARBRES = {
    f.relative_to(SCRIPTS).as_posix(): ast.parse(f.read_text(encoding="utf-8"))
    for f in sorted(SCRIPTS.rglob("*.py"))
    if f.name != "__init__.py"
}

# Ce que chaque paquet peut importer, en plus de lui-même. 2a, 2b et 2c vont dans cet ordre.
SOURCES = {"socle", "dossier_du_cours", "sources_du_cours"}
REDACTION = SOURCES | {"texte_de_travail", "mise_en_forme"}
PERMIS = {
    "socle": set(),
    "dossier_du_cours": {"socle"},
    "sources_du_cours": {"socle", "dossier_du_cours"},
    "texte_de_travail": {"socle", "dossier_du_cours"},
    "pivot_du_cours": {"socle"},
    "mise_en_forme": {"socle"},
    "phase0": {"socle"},
    "phase1": SOURCES,
    "phase2a": REDACTION,
    "phase2b": REDACTION | {"pivot_du_cours", "phase2a"},
    "phase2c": REDACTION | {"pivot_du_cours", "phase2a", "phase2b"},
    "phase3": {"socle", "pivot_du_cours", "mise_en_forme"},
}

# Les libellés d'export ne sont écrits que dans la phase 3 : en ajouter un ne touche à aucune autre.
LIBELLES = "|".join(re.escape(libelle) for libelle, _ in TYPES.values())
EXPORTS = rf"exports\.json|{LIBELLES}"
# Le dossier de travail et ses fichiers. « lots » seul est une clé du pivot : on n'y arrive que par « travail ».
TRAVAIL = r"(^|[/\\])travail([/\\]|$)|[/\\]lots([/\\]|$)|^lots[/\\]|(infos|fiche|exports|ecoute)\.json"
CHAINES_INTERDITES = {
    "phase1": r"(^|[/\\])lots([/\\]|$)|redige|pivot",
    "texte_de_travail": EXPORTS,
    "phase2a": EXPORTS,
    "phase2b": EXPORTS,
    "phase2c": EXPORTS,
    "phase3": TRAVAIL,
    "pivot_du_cours": rf"{TRAVAIL}|{LIBELLES}",
    "mise_en_forme": TRAVAIL,
}

# Le rangement d'un cours, et celui d'avant, que la migration est seule à lire.
CONNAISSENT_LES_CHEMINS = {
    "dossier_du_cours/chemins_du_cours.py",
    "dossier_du_cours/ancien_rangement.py",
}

# « verifier » compare le pivot à l'ancien texte. Part avec l'outil, quand il n'y a plus d'ancien cours.
IMPORT_DE_LA_MIGRATION = ["0-migrer-cours.py importe phase2b/pivot/comparer_texte_d_avant.py"]


def phase(chemin):
    """Le paquet d'un fichier : son premier dossier, ou le numéro d'un script d'entrée."""
    dossier, _, reste = chemin.partition("/")
    paquet = dossier if reste else "phase" + chemin.partition("-")[0]
    if paquet not in PERMIS:
        raise AssertionError(f"{chemin} : aucune phase, le ranger dans un paquet de PERMIS")
    return paquet


def importes(arbre):
    """Nom complet de chaque module importé, où que ce soit dans le fichier."""
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            yield from (a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            yield from (f"{'.' * n.level}{n.module or ''}.{a.name}" for a in n.names)


def fichier(module):
    """Le fichier du skill qui porte ce module, ou None. « socle.x.fonction » donne socle/x.py."""
    while module:
        if (chemin := module.replace(".", "/") + ".py") in ARBRES:
            return chemin
        module = module.rpartition(".")[0]


def chaines(arbre):
    return [n.value for n in ast.walk(arbre) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def chaines_du_code(arbre):
    """Sans les docstrings : elles expliquent, elles n'ouvrent aucun fichier."""
    avec_docstring = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
    docstrings = [ast.get_docstring(n, clean=False) for n in ast.walk(arbre) if isinstance(n, avec_docstring)]
    return (Counter(chaines(arbre)) - Counter(docstrings)).keys()


class Frontiere(unittest.TestCase):
    """Qui importe quoi, d'après PERMIS, et ce qu'une phase ne cite pas."""

    maxDiff = None

    def test_imports_permis_a_chaque_phase(self):
        fautes = []
        for f, arbre in ARBRES.items():
            permis = PERMIS[phase(f)] | {phase(f)}
            if "/" not in f:
                permis |= {"dossier_du_cours"}
            vers = {fichier(m) for m in importes(arbre)} - {None}
            fautes += [f"{f} importe {v}" for v in vers if phase(v) not in permis]
        self.assertEqual(sorted(fautes), IMPORT_DE_LA_MIGRATION)

    def test_imports_interdits_partout(self):
        fautes = []
        for f, arbre in ARBRES.items():
            modules = set(importes(arbre))
            # Un import relatif échapperait à la table ; import_module sert à charger un point d'entrée.
            fautes += [f"{f} importe {m}" for m in modules if m.startswith(".")]
            if "import_module" in (SCRIPTS / f).read_text(encoding="utf-8"):
                fautes.append(f"{f} cite import_module")
            # L'installation tourne avant que l'environnement existe : bibliothèque standard seulement.
            if "/" in f and phase(f) in {"socle", "phase0"}:
                ailleurs = {m for m in modules if not fichier(m)}
                fautes += [f"{f} importe {m}" for m in ailleurs if m.split(".")[0] not in sys.stdlib_module_names]
        self.assertEqual(fautes, [])

    def test_aucun_cycle(self):
        # prepare() lève CycleError, qui montre le cycle. La table d'abord, puis les dossiers d'une même phase.
        TopologicalSorter(PERMIS).prepare()
        vers = {}
        for f, arbre in ARBRES.items():
            dossier = f.rpartition("/")[0]
            voisins = {v.rpartition("/")[0] for m in importes(arbre) if (v := fichier(m)) and phase(v) == phase(f)}
            vers.setdefault(dossier, set()).update(voisins - {dossier})
        TopologicalSorter(vers).prepare()

    def test_chaines_interdites_a_une_phase(self):
        fautes = [
            f"{f} contient {c!r}"
            for f, arbre in ARBRES.items()
            if (motif := CHAINES_INTERDITES.get(phase(f)))
            for c in chaines_du_code(arbre)
            if re.search(motif, c)
        ]
        self.assertEqual(fautes, [])

    def test_un_seul_module_connait_les_chemins_d_un_cours(self):
        noms = r"travail|(infos|fiche|exports|pivot|migration|diapos|horodatages|transcription|ecoute)\.json"
        motif = rf"^({noms}|sources-consultees\.json|(segments|sous-titres)\.jsonl|(ressource|retours)\.md)$"
        motif += r"|^(travail|sources)/\S*$"
        fautes = [
            f"{f} contient {c!r}"
            for f, arbre in ARBRES.items()
            if f not in CONNAISSENT_LES_CHEMINS
            for c in chaines_du_code(arbre)
            if re.search(motif, c)
        ]
        self.assertEqual(fautes, [], "demander le chemin à dossier_du_cours/chemins_du_cours.py")

    def test_aucune_regle_dans_le_moteur(self):
        # Hors de scripts/, restent exprès : la légende 🗣 et les réponses proposées de la page d'écoute, qui parlent du
        # format commun, et les classes CSS des encadrés, qui suivent « genre », une clé du moteur.
        regles = list((SKILL / "regles").glob("*/*"))
        profils = [json.loads(f.read_text(encoding="utf-8")) for f in regles if f.name == "profil.json"]
        interdits = {e["mot"] for p in profils for e in p["encadres"]} | {f.stem for f in regles if f.suffix == ".md"}
        self.assertTrue(interdits)
        motif = re.compile(rf"\b({'|'.join(sorted(interdits))})\b")
        fautes = [
            f"{f} contient {m[1]!r}"
            for f, arbre in ARBRES.items()
            for c in chaines_du_code(arbre)
            for m in motif.finditer(c)
        ]
        self.assertEqual(fautes, [])

    def test_aucun_message_d_erreur_ne_cite_un_script(self):
        # Chaque renommage casserait le message : il dit quoi faire, l'étape dit avec quel script.
        fautes = [
            f"{f} cite {script}"
            for f, arbre in ARBRES.items()
            if "/" in f
            for n in ast.walk(arbre)
            if isinstance(n, ast.Raise) or isinstance(n, ast.Call) and getattr(n.func, "id", "") == "erreur"
            for c in chaines(n)
            for script in re.findall(r"\d[abc]?-[\w-]+\.py", c)
        ]
        self.assertEqual(fautes, [])


class Convention(unittest.TestCase):
    """Comment un fichier se nomme."""

    maxDiff = None

    def test_noms_des_fichiers(self):
        def fautifs(motif, forme):
            return [
                f.relative_to(SKILL).as_posix()
                for f in SKILL.glob(motif)
                if f.name != "__pycache__" and not re.match(forme, f.name)
            ]

        numero = r"(0|1|2a|2b|2c|3)-"
        fautes = fautifs("scripts/*.py", numero + r"[a-z]+(-[a-z]+)+\.py$")
        fautes += [
            f"scripts/{d.name}" for d in SCRIPTS.iterdir() if d.is_dir() and d.name not in {*PERMIS, "__pycache__"}
        ]
        fautes += fautifs("etapes/*", numero)
        fautes += fautifs("workflows/*", r"(0|1|2|2a|2b|2c|3)-")  # 2 : toute la phase 2
        fautes += fautifs("regles/*/*", numero + r"|profil\.json$")
        fautes += fautifs("references/agents-des-workflows/*", numero + r"|regles-de-chaque-agent\.md$")
        fautes += fautifs("assets/*", numero + "|icones$")
        # Au moins deux mots, sauf une icône : son nom est la clé « genre » d'un encadré, une donnée.
        fautes += [f"scripts/{f}" for f in ARBRES if "/" in f and "_" not in f.rpartition("/")[2]]
        fautes += [f for f in fautifs("assets/*/*", r".*-") if not f.startswith("assets/icones/")]
        self.assertEqual(fautes, [])

    def test_aucun_nom_en_double(self):
        assets = [f.name for f in (SKILL / "assets").rglob("*") if f.is_file()]
        fautes = [
            nom
            for noms in ([f.rpartition("/")[2] for f in ARBRES], assets)
            for nom, fois in Counter(noms).items()
            if fois > 1
        ]
        self.assertEqual(fautes, [])


if __name__ == "__main__":
    unittest.main()
