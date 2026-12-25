"""Tests du rangement en trois phases : ce qu'un fichier du skill importe ou cite, et comment il se nomme.

Une faute connue est rangée sous le lot du plan 2026-12-25-refactor-trois-phases.md qui la retire. Une faute nouvelle
fait échouer le test, une exception devenue inutile aussi. Un échec ici : corriger le rangement, pas le test.
"""

import ast
import re
import sys
import unittest
from collections import Counter
from graphlib import TopologicalSorter

from banc import SKILL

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

# Les noms d'avant le lot I. Un fichier que le lot B sort d'une phase reste dans cette phase tant qu'il n'a pas bougé.
ANCIENS = {
    "dossier_du_cours": "cours/creation.py cours/dossier.py cours/registre.py",
    "texte_de_travail": "cours/corrections.py cours/lots.py cours/parties.py",
    "mise_en_forme": "cours/extraits.py cours/personnes.py cours/relecture.py",
    "phase0": "environnement/",
    "phase1": "recuperation/ diapos/ livraison/nettoyage.py 2-analyser-support.py 2-extraire-diapos.py",
    "phase2a": "transcription/ repartition/ redaction/ cours/verrous.py "
    "3-transcrire-audio.py 3-repartir-cours.py 4-decouper-en-lots.py",
    "phase2b": "transcription/relecture.py redaction/controles/ redaction/assemblage.py redaction/echantillon.py "
    "cours/fiche_technique.py 5-controler-et-assembler.py",
    "phase2c": "ecoute/ redaction/decisions.py 6-ecouter-et-corriger.py 6-trancher-doutes.py",
    "phase3": "pdf/ livraison/ redaction/tableau.py 7-creer-pdf.py 8-livrer-fichiers.py",
}
# Un paquet définitif, « phase2a/ », ou un script d'entrée définitif, « 2a-… ».
DEBUTS = [(debut, p) for p in PERMIS for debut in (f"{p}/", p.removeprefix("phase") + "-")]
DEBUTS += [(debut, p) for p, debuts in ANCIENS.items() for debut in debuts.split()]

# Le dossier de travail et ses fichiers. « lots » dans une phrase ou un nom de script n'est pas un chemin.
TRAVAIL = r"(^|[/\\])(travail|lots)([/\\]|$)|(infos|fiche|exports|ecoute)\.json"
CHAINES_INTERDITES = {
    "phase1": r"(^|[/\\])lots([/\\]|$)|redige|pivot",
    "phase3": TRAVAIL,
    "pivot_du_cours": TRAVAIL,
    "mise_en_forme": TRAVAIL,
}
# À ajouter ici quand l'objet existera :
# lot C : aucun mot d'encadré d'un profil.json ni nom de fichier de regles/ dans scripts/ (3.4, point 5)
# lot D : pivot public (3.4, point 7)
# lot E : ni exports.json ni libellé d'export en phase 2, texte_de_travail/, pivot_du_cours/ (3.4, point 4)
# lot E : contenu du dossier d'export (3.4, point 7) et noms de ses fichiers (3.1, point 7)

# Les exceptions : {lot qui la retire: [fautes]}.
IMPORTS_FAUTIFS = {
    "B": [
        "ecoute/rendu.py importe pdf/contenu.py",
        "repartition/composition.py importe diapos/extraction.py",
        "repartition/composition.py importe diapos/planches.py",
        "repartition/composition.py importe ecoute/serveur.py",
        "repartition/composition.py importe transcription/relecture.py",
        "repartition/recalage.py importe recuperation/recadrage.py",
    ],
    "E": [
        "8-livrer-fichiers.py importe livraison/nettoyage.py",
        "cours/creation.py importe cours/fiche_technique.py",
        "livraison/copie.py importe cours/dossier.py",
        "livraison/copie.py importe cours/verrous.py",
        "pdf/bilans.py importe cours/corrections.py",
        "pdf/document.py importe cours/corrections.py",
        "pdf/document.py importe cours/dossier.py",
        "pdf/document.py importe cours/verrous.py",
        "pdf/document.py importe redaction/assemblage.py",
        "pdf/document.py importe redaction/controles/ensemble.py",
        "pdf/fiche.py importe cours/corrections.py",
        "recuperation/sous_titres.py importe cours/fiche_technique.py",
        "redaction/assemblage.py importe redaction/tableau.py",
        "redaction/tableau.py importe cours/corrections.py",
        "repartition/composition.py importe cours/fiche_technique.py",
        "transcription/lancement.py importe cours/fiche_technique.py",
    ],
    "H": [
        "cours/dossier.py importe cours/lots.py",
        "cours/dossier.py importe cours/parties.py",
    ],
    "I": [
        "3-transcrire-audio.py importe transcription/relecture.py",
    ],
}
CHAINES_FAUTIVES = {
    "E": [
        "7-creer-pdf.py contient 'infos.json'",
        "7-creer-pdf.py contient 'travail'",
        "livraison/copie.py contient 'travail'",
    ],
    "H": [
        "2-extraire-diapos.py contient '*.redige.md'",
        "2-extraire-diapos.py contient 'lots'",
    ],
}
SCRIPTS_CITES = {
    "B": [
        "cours/dossier.py cite 0-suivre-cours.py",
        "cours/verrous.py cite 0-suivre-cours.py",
        "cours/verrous.py cite 6-ecouter-et-corriger.py",
        "diapos/support/remplacement.py cite 2-extraire-diapos.py",
        "ecoute/serveur.py cite 1-recuperer-video.py",
        "pdf/document.py cite 6-trancher-doutes.py",
        "redaction/lots.py cite 3-transcrire-audio.py",
        "repartition/composition.py cite 3-transcrire-audio.py",
        "transcription/audio.py cite 1-recuperer-video.py",
    ],
}
NOMS_A_CHANGER = {
    "B": """
        scripts/cours/extraits.py scripts/cours/personnes.py scripts/cours/relecture.py
        scripts/diapos/planches.py
        scripts/ecoute/blocs.py
        scripts/pdf/contenu.py
        scripts/recuperation/recadrage.py
        scripts/redaction/entete.py scripts/redaction/marques.py
    """.split(),
    "C": """
        scripts/pdf/reperes.py
    """.split(),
    "E": """
        scripts/8-livrer-fichiers.py
        scripts/livraison/nom.py
    """.split(),
    "F": """
        scripts/cours/verrous.py
    """.split(),
    "I": """
        assets/ecoute assets/pdf
        assets/ecoute/accueil.css assets/ecoute/accueil.html assets/ecoute/accueil.js assets/ecoute/avancement.js
        assets/ecoute/blancs.js assets/ecoute/bloc.js assets/ecoute/champ.js assets/ecoute/depart.js
        assets/ecoute/deplacement.js assets/ecoute/diapo.js assets/ecoute/dom.js assets/ecoute/ecoute.css
        assets/ecoute/ecoute.html assets/ecoute/ecoute.js assets/ecoute/enregistrement.js assets/ecoute/etat.js
        assets/ecoute/fin.js assets/ecoute/lecteur.js assets/ecoute/liste.js assets/ecoute/markdown.js
        assets/ecoute/note.js assets/ecoute/paragraphe.js assets/ecoute/point.js assets/ecoute/reperes.js
        assets/ecoute/suivi.js assets/ecoute/temps.js
        assets/pdf/document.css
        etapes/2-extraire-diapos.md etapes/4-rediger.md etapes/5-relire.md etapes/6-trancher.md
        etapes/7-creer-pdf.md etapes/8-livrer.md
        scripts/2-analyser-support.py scripts/2-extraire-diapos.py scripts/3-repartir-cours.py
        scripts/3-transcrire-audio.py scripts/4-decouper-en-lots.py scripts/5-controler-et-assembler.py
        scripts/6-ecouter-et-corriger.py scripts/6-trancher-doutes.py scripts/7-creer-pdf.py scripts/cours
        scripts/diapos scripts/ecoute scripts/environnement scripts/livraison scripts/pdf scripts/recuperation
        scripts/redaction scripts/repartition scripts/transcription
        scripts/cours/corrections.py scripts/cours/creation.py scripts/cours/dossier.py scripts/cours/lots.py
        scripts/cours/parties.py scripts/cours/registre.py
        scripts/diapos/bandes.py scripts/diapos/calage.py scripts/diapos/detection.py scripts/diapos/doublons.py
        scripts/diapos/extraction.py scripts/diapos/titres.py scripts/diapos/video.py
        scripts/diapos/support/appariement.py scripts/diapos/support/choix.py scripts/diapos/support/comparaison.py
        scripts/diapos/support/conversion.py scripts/diapos/support/remplacement.py
        scripts/ecoute/accueil.py scripts/ecoute/avancement.py scripts/ecoute/deplacement.py
        scripts/ecoute/donnees.py scripts/ecoute/etat.py scripts/ecoute/paragraphes.py scripts/ecoute/raccourci.py
        scripts/ecoute/rendu.py scripts/ecoute/report.py scripts/ecoute/serveur.py
        scripts/environnement/etat.py scripts/environnement/installation.py
        scripts/livraison/copie.py scripts/livraison/nettoyage.py
        scripts/pdf/balises.py scripts/pdf/bilans.py scripts/pdf/document.py scripts/pdf/etapes.py
        scripts/pdf/fiche.py scripts/pdf/garde.py scripts/pdf/impression.py scripts/pdf/notice.py
        scripts/pdf/pied.py scripts/pdf/protection.py scripts/pdf/sections.py
        scripts/recuperation/documents.py scripts/recuperation/flux.py scripts/recuperation/liste.py
        scripts/recuperation/panopto.py scripts/recuperation/youtube.py
        scripts/redaction/assemblage.py scripts/redaction/decisions.py scripts/redaction/echantillon.py
        scripts/redaction/lots.py scripts/redaction/tableau.py
        scripts/redaction/controles/diapos.py scripts/redaction/controles/doutes.py
        scripts/redaction/controles/ecarts.py scripts/redaction/controles/ensemble.py
        scripts/redaction/controles/longueurs.py scripts/redaction/controles/nombres.py
        scripts/redaction/controles/oral.py
        scripts/repartition/apercu.py scripts/repartition/composition.py scripts/repartition/confirmation.py
        scripts/repartition/recalage.py scripts/repartition/son.py
        scripts/socle/chemins.py scripts/socle/console.py scripts/socle/fichiers.py scripts/socle/materiel.py
        scripts/socle/noms.py scripts/socle/temps.py
        scripts/transcription/audio.py scripts/transcription/essai.py scripts/transcription/lancement.py
        scripts/transcription/modele.py scripts/transcription/phrases.py scripts/transcription/relecture.py
        scripts/transcription/reprise.py scripts/transcription/tour.py
        workflows/plusieurs-cours.js workflows/repartition.js workflows/reprise.js workflows/resume.js
        workflows/texte.js
    """.split(),
}
DOUBLONS = {"B": ["relecture.py"], "I": ["etat.py", "lots.py"]}


def phase(chemin):
    """Le paquet définitif d'un fichier : la ligne la plus précise l'emporte."""
    rangs = [(len(debut), p) for debut, p in DEBUTS if chemin.startswith(debut)]
    if not rangs:
        raise AssertionError(f"{chemin} : aucune phase, le ranger dans un paquet de PERMIS")
    return max(rangs)[1]


def importes(arbre):
    """Nom complet de chaque module importé, où que ce soit dans le fichier."""
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            yield from (a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            yield from (f"{'.' * n.level}{n.module or ''}.{a.name}" for a in n.names)


def fichier(module):
    """Le fichier du skill qui porte ce module, ou None. « cours.dossier.Cours » donne cours/dossier.py."""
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


class AvecExceptions(unittest.TestCase):
    maxDiff = None

    def comparer(self, fautes, exceptions):
        prevues = {faute: lot for lot, liste in exceptions.items() for faute in liste}
        self.assertEqual(sorted(set(fautes) - set(prevues)), [], "fautes nouvelles")
        inutiles = [f"lot {lot} : {faute}" for faute, lot in prevues.items() if faute not in fautes]
        self.assertEqual(inutiles, [], "exceptions devenues inutiles, à retirer de la liste")


class Frontiere(AvecExceptions):
    """Section 3.4 du plan."""

    def test_imports_permis_a_chaque_phase(self):
        fautes = []
        for f, arbre in ARBRES.items():
            permis = PERMIS[phase(f)] | {phase(f)}
            if "/" not in f:
                permis |= {"dossier_du_cours"}
            vers = {fichier(m) for m in importes(arbre)} - {None}
            fautes += [f"{f} importe {v}" for v in vers if phase(v) not in permis]
        self.comparer(fautes, IMPORTS_FAUTIFS)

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
        self.comparer(fautes, CHAINES_FAUTIVES)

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
        self.comparer(fautes, SCRIPTS_CITES)


class Convention(AvecExceptions):
    """Section 3.1 du plan."""

    def test_noms_des_fichiers(self):
        def fautifs(motif, forme):
            return [
                f.relative_to(SKILL).as_posix()
                for f in SKILL.glob(motif)
                if f.name != "__pycache__" and not re.match(forme, f.name)
            ]

        numero = r"(0|1|2a|2b|2c|3)-"
        fautes = fautifs("scripts/*.py", numero + r"[a-z]+(-[a-z]+)+\.py$")
        # « 3-transcrire-audio.py » a la bonne forme, mais son 3 est celui de l'ancienne étape.
        fautes += [f"scripts/{f}" for f in ARBRES if re.match(numero, f) and phase(f) != "phase" + f.split("-")[0]]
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
        self.comparer(fautes, NOMS_A_CHANGER)

    def test_aucun_nom_en_double(self):
        assets = [f.name for f in (SKILL / "assets").rglob("*") if f.is_file()]
        fautes = [
            nom
            for noms in ([f.rpartition("/")[2] for f in ARBRES], assets)
            for nom, fois in Counter(noms).items()
            if fois > 1
        ]
        self.comparer(fautes, DOUBLONS)


if __name__ == "__main__":
    unittest.main()
