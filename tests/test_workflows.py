"""Tests des workflows : joués dans Node avec de faux agents."""

import json
import re
import shutil
import subprocess
import unittest

from banc import SKILL

# Ce que l'outil Workflow fournit au script. Une erreur dans parallel ou pipeline donne null.
# Un agent répond d'après `pannes` : null pour une panne, un modèle, ou l'objet que son format demande ; une liste, un
# élément par appel.
BANC = """
const [source, args, pannes, enfants] = JSON.parse(require('fs').readFileSync(0, 'utf8'))
const appels = []
const agent = async (consigne, options) => {
  appels.push({ label: options.label, modele: options.model, effort: options.effort, consigne })
  let r = pannes[options.label]
  if (Array.isArray(r)) r = r.length > 1 ? r.shift() : r[0]
  if (r === null) throw new Error('panne')
  return typeof r === 'object' ? r : { modele: r ?? `claude-${options.model}`, rapport: options.label }
}
const parallel = fs => Promise.all(fs.map(f => Promise.resolve().then(f).catch(() => null)))
const pipeline = (items, ...etapes) => parallel(items.map((item, i) => async () => {
  let r = item
  for (const etape of etapes) r = await etape(r, item, i)
  return r
}))
const Script = Object.getPrototypeOf(async () => {}).constructor
const executer = (source, args, workflow) =>
  new Script(
    'args', 'agent', 'parallel', 'pipeline', 'log', 'workflow', source.replace('export const meta', 'const meta'),
  )(
    args, agent, parallel, pipeline, () => {}, workflow,
  )
const enfant = ({ scriptPath }, args) => executer(enfants[scriptPath.split('/').pop()], args, () => {
  throw new Error('un seul niveau')
})
executer(source, args, enfant).then(resultat => console.log(JSON.stringify({ resultat, appels })), e => {
  console.error(e.message)
  process.exit(1)
})
"""
COURS = {"skill": "S", "regles": "R", "cours": "C", "parties": "## Une partie", "niveau": 3}


@unittest.skipUnless(shutil.which("node"), "Node absent")
class Workflows(unittest.TestCase):
    def jouer(self, nom, args, pannes=None):
        """pannes : nom d'un agent, puis None s'il échoue, le modèle qui l'a remplacé, ou ce qu'il rend."""
        source = (SKILL / "workflows" / nom).read_text(encoding="utf-8")
        self.assertTrue(source.startswith("export const meta = {"), nom)
        enfants = {f.name: f.read_text(encoding="utf-8") for f in (SKILL / "workflows").glob("*.js")}
        entree = json.dumps([source, args, pannes or {}, enfants])
        r = subprocess.run(["node", "-e", BANC], input=entree, capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            raise ValueError(r.stderr)
        sortie = json.loads(r.stdout)
        return sortie["resultat"], sortie["appels"]

    def test_texte_un_redacteur_par_lot_un_relecteur_pour_trois(self):
        r, appels = self.jouer("2-rediger-lots.js", {**COURS, "lots": ["01", "02", "03", "04"]})
        self.assertEqual(
            sorted((a["label"], a["modele"]) for a in appels),
            [
                *[(f"relire {lots}", "opus") for lots in ("01, 02, 03", "04")],
                *[(f"rédiger 0{n}", "sonnet") for n in range(1, 5)],
            ],
        )
        self.assertEqual((r["a_rediger"], r["a_relire"]), ([], []))
        self.assertEqual([x["lots"] for x in r["relectures"]], [["01", "02", "03"], ["04"]])

    def test_texte_dit_les_lots_a_refaire(self):
        pannes = {"rédiger 02": None, "relire 04": None}
        r, _ = self.jouer("2-rediger-lots.js", {**COURS, "lots": ["01", "02", "03", "04"]}, pannes)
        self.assertEqual((r["a_rediger"], r["a_relire"]), (["02"], ["04"]))
        self.assertEqual(r["relectures"][0]["lots"], ["01", "03"])

    def test_texte_une_relecture_sans_opus_ne_compte_pas(self):
        r, _ = self.jouer("2-rediger-lots.js", {**COURS, "lots": ["01"]}, {"relire 01": "claude-sonnet"})
        self.assertEqual(r["a_relire"], ["01"])

    def test_texte_ne_redige_pas_deux_fois(self):
        r, appels = self.jouer("2-rediger-lots.js", {**COURS, "lots": ["01", "02"], "deja_rediges": ["01"]})
        self.assertEqual([a["label"] for a in appels], ["rédiger 02", "relire 01, 02"])
        self.assertEqual(r["a_relire"], [])

    def test_resume_relu_par_un_autre_agent(self):
        r, appels = self.jouer("2b-resumer-lots.js", {**COURS, "lots": ["01", "02", "03", "04"]}, {"écrire 04": None})
        self.assertEqual(sorted(a["label"] for a in appels), ["relire 01, 02, 03", "écrire 01, 02, 03", "écrire 04"])
        self.assertEqual((r["a_ecrire"], r["a_relire"]), (["04"], []))

    def test_args_incomplets_refuses(self):
        for nom in (
            "2a-repartir-cours.js",
            "2-rediger-lots.js",
            "2b-resumer-lots.js",
            "2-produire-texte-du-cours.js",
            "2c-reprendre-cours.js",
            "3-exporter-cours.js",
        ):
            for args in (json.dumps({**COURS, "lots": ["01"]}), {**COURS, "lots": []}):
                with self.assertRaisesRegex(ValueError, "args attendus"):
                    self.jouer(nom, args)

    def test_sans_les_regles_rien_ne_part(self):
        groupes = [{"nom": "a", "cours": ["D/a"]}]
        for nom, args in (
            ("2a-repartir-cours.js", {"py": "P", "groupes": groupes}),
            ("2-rediger-lots.js", {"cours": "C", "parties": "## Une partie", "lots": ["01"]}),
            ("2b-resumer-lots.js", {"cours": "C", "lots": ["01"]}),
            ("2-produire-texte-du-cours.js", {"py": "P", "cours": ["D/a"]}),
            ("2c-reprendre-cours.js", {"py": "P", "cours": [{"dossier": "D/a"}]}),
            ("3-exporter-cours.js", {"py": "P", "cours": [{"dossier": "D/a"}]}),
        ):
            with self.subTest(nom), self.assertRaisesRegex(ValueError, "args attendus : {skill, regles, "):
                self.jouer(nom, {"skill": "S", **args})

    PREPARE = {
        "etat": "à faire",
        "raison": "",
        "lots": ["01", "02"],
        "rediges": [],
        "relu": False,
        "resumes": [],
        "niveau": 3,
        "parties": "## Une partie",
        "termes": "",
        "trous": ["12:00-12:40"],
    }

    def agents(self, nom, **prepare):
        return {
            f"préparer {nom}": {**self.PREPARE, **prepare},
            f"enquêter {nom}": {"deuxieme_lecture": "faite", "signaler": ["trou"]},
            "dater 01, 02": {"enregistres": ["01", "02"], "signaler": []},
            f"finir {nom}": {"assemble": True, "points": 3, "signaler": ["dépassé"]},
        }

    def plusieurs(self, cours, reponses, **args):
        args = {"skill": "S", "regles": "R", "py": "P", "cours": cours, **args}
        return self.jouer("2-produire-texte-du-cours.js", args, reponses)

    def test_plusieurs_cours_du_decoupage_a_l_assemblage(self):
        r, appels = self.plusieurs(["D/a"], self.agents("a"))
        self.assertEqual(
            [(a["label"], a["modele"], a["effort"]) for a in appels],
            [
                ("préparer a", "sonnet", "high"),
                ("rédiger 01", "sonnet", "high"),
                ("rédiger 02", "sonnet", "high"),
                ("relire 01, 02", "opus", "medium"),
                ("enquêter a", "sonnet", "high"),
                ("écrire 01, 02", "opus", "medium"),
                ("dater 01, 02", "sonnet", "medium"),
                ("relire 01, 02", "opus", "medium"),
                ("finir a", "sonnet", "high"),
            ],
        )
        pret = {
            "cours": "D/a",
            "etat": "prêt",
            "points": 3,
            "deuxieme_lecture": "faite",
            "signaler": ["trou", "dépassé"],
        }
        self.assertEqual(r, {"prets": [pret], "deja_finis": [], "echecs": []})
        self.assertIn("12:00-12:40", appels[4]["consigne"])
        # Chaque agent sait où sont les règles, ceux des workflows lancés par celui-ci compris.
        for a in appels:
            attendu = "<py> est P." if a["label"].startswith("dater") else "<regles> est R."
            self.assertIn(attendu, a["consigne"], a["label"])

    def test_dater_un_agent_pour_trois_lots(self):
        args = {"skill": "S", "py": "P", "cours": "C", "lots": ["01", "02", "03", "04"]}
        pannes = {"dater 01, 02, 03": {"enregistres": ["01", "03"], "signaler": ["bizarre"]}, "dater 04": None}
        r, appels = self.jouer("2b-dater-paragraphes.js", args, pannes)
        self.assertEqual({a["modele"] for a in appels}, {"sonnet"})
        self.assertEqual(r, {"a_dater": ["02", "04"], "signaler": ["bizarre"]})
        with self.assertRaisesRegex(ValueError, "args attendus"):
            self.jouer("2b-dater-paragraphes.js", {**args, "py": ""})

    def test_des_heures_manquantes_n_arretent_pas_le_cours(self):
        r, appels = self.plusieurs(["D/a"], {**self.agents("a"), "dater 01, 02": None})
        self.assertEqual(sum(a["label"] == "dater 01, 02" for a in appels), 2)
        self.assertIn("heures des paragraphes pas notées, lots 01, 02", r["prets"][0]["signaler"])

    def test_a_chaque_niveau_seules_les_sources_changent(self):
        consigne = re.compile(r"[SR]/[\w./-]+\.md")
        suites = []
        for niveau in (1, 2, 3):
            for lecture, rendue in ((True, "faite"), (False, "à faire")):
                with self.subTest(niveau=niveau, lecture=lecture):
                    reponses = self.agents("a", niveau=niveau)
                    reponses["enquêter a"]["deuxieme_lecture"] = rendue
                    r, appels = self.plusieurs(["D/a"], reponses, deuxieme_lecture=lecture)
                    self.assertEqual(r["prets"][0]["deuxieme_lecture"], rendue)
                    suites.append([(a["label"], consigne.findall(a["consigne"])) for a in appels])
                    dites = {a["label"]: a["consigne"] for a in appels if "Sources externes : " in a["consigne"]}
                    self.assertEqual(list(dites), ["relire 01, 02", "enquêter a"])
                    for texte in dites.values():
                        self.assertIn(f"Sources externes : {'activées' if niveau == 3 else 'désactivées'}.", texte)
                    self.assertEqual("ne lance pas 2b-reecouter-passages.py" in dites["enquêter a"], not lecture)
        # Relecture par Opus, enquête et résumé relu sont dus à tous les niveaux.
        self.assertEqual(suites, suites[:1] * 6)

    def test_le_niveau_donne_l_emporte_sur_celui_du_cours(self):
        for donne, du_cours, dit in ((1, 3, "désactivées"), (3, 1, "activées")):
            _, appels = self.plusieurs(["D/a"], self.agents("a", niveau=du_cours), niveau=donne)
            self.assertIn(f"Niveau de relecture demandé : {donne}.", appels[0]["consigne"])
            for a in appels:
                if "Sources externes" in a["consigne"]:
                    self.assertIn(f"Sources externes : {dit}.", a["consigne"])
        _, appels = self.plusieurs(["D/a"], self.agents("a"))
        self.assertIn("demandé : aucun, garder celui du cours.", appels[0]["consigne"])

    def test_un_niveau_inconnu_est_refuse(self):
        for niveau in (0, 4, "3", None):
            with self.subTest(niveau), self.assertRaisesRegex(ValueError, "niveau attendu : 1, 2 ou 3"):
                self.plusieurs(["D/a"], {}, niveau=niveau)
            with self.subTest(niveau), self.assertRaisesRegex(ValueError, "niveau attendu : 1, 2 ou 3"):
                self.jouer("2-rediger-lots.js", {**COURS, "lots": ["01"], "niveau": niveau})

    def test_plusieurs_cours_un_echec_n_arrete_pas_les_autres(self):
        reponses = {
            **self.agents("a", etat="déjà fini", lots=[]),
            **self.agents("b", etat="impossible", raison="transcription pas terminée", lots=[]),
            **self.agents("c", relu=True, lots=["07"], resumes=["07"]),
            "préparer d": None,
        }
        r, appels = self.plusieurs(["D/a", "D/b", "D/c", "D/d"], reponses)
        self.assertEqual(r["deja_finis"], ["D/a"])
        self.assertEqual([x["cours"] for x in r["prets"]], ["D/c"])
        self.assertEqual(
            [(x["cours"], x["raison"][:13]) for x in r["echecs"]], [("D/b", "transcription"), ("D/d", "« Préparer » ")]
        )
        # Déjà relu et résumé : seule la fin reste. Un agent en panne est relancé une fois.
        self.assertEqual([a["label"] for a in appels if a["label"].endswith(" c")], ["préparer c", "finir c"])
        self.assertEqual(sum(a["label"] == "préparer d" for a in appels), 2)

    def test_plusieurs_cours_s_arrete_sans_relecture_par_opus(self):
        r, appels = self.plusieurs(["D/a"], {**self.agents("a"), "relire 01, 02": "claude-sonnet"})
        self.assertIn("sans relecture par Opus : 01, 02", r["echecs"][0]["raison"])
        # Relancé une fois, sans rédiger à nouveau, puis plus rien.
        self.assertEqual(
            [a["label"] for a in appels],
            ["préparer a", "rédiger 01", "rédiger 02", "relire 01, 02", "relire 01, 02"],
        )

    def reprendre(self, controle, **cours):
        controle = {"assemble": True, "points": 0, "questions": [], "signaler": [], **controle}
        reponses = {
            "intégrer a": {"modifications": "m", "resumes_modifies": [], "questions": []},
            "contrôler a": controle,
        }
        args = {"skill": "S", "regles": "R", "py": "P", "cours": [{"dossier": "D/a", **cours}]}
        r, appels = self.jouer("2c-reprendre-cours.js", args, reponses)
        # Quoi qu'il arrive, la reprise s'arrête au contrôle : exporter est un autre workflow.
        self.assertEqual([(a["label"], a["modele"]) for a in appels], [("intégrer a", "opus"), ("contrôler a", "opus")])
        return r, appels[-1]["consigne"]

    def test_reprise_jusqu_au_cours_assemble(self):
        r, consigne = self.reprendre({}, demandes="retire la phrase")
        self.assertEqual((r["prets"][0]["cours"], r["a_voir_avec_la_personne"], r["echecs"]), ("D/a", [], []))
        self.assertIn("retire la phrase", consigne)

    def test_reprise_rend_ce_que_la_personne_doit_trancher(self):
        for controle in ({"points": 1}, {"questions": ["?"]}):
            r, _ = self.reprendre(controle)
            self.assertEqual((len(r["a_voir_avec_la_personne"]), r["prets"]), (1, []), controle)
        r, _ = self.reprendre({"assemble": False, "signaler": ["erreur"]})
        self.assertEqual(r["echecs"][0]["raison"], "pas assemblé : erreur")

    def test_export_un_agent_par_cours(self):
        def rendu(etat):
            return {"etat": etat, "raison": "", "export": "E", "pdf": "", "livre": "", "signaler": []}

        noms = {"a": "terminé", "b": "à trancher", "c": "mot de passe à taper", "d": "échec"}
        cours = [{"dossier": f"D/{n}"} for n in [*noms, "e"]]
        cours[0] |= {"final": "F", "pdf_seul": True, "definitif": True, "demandes": "retire la phrase"}
        reponses = {f"exporter {n}": rendu(etat) for n, etat in noms.items()} | {"exporter e": None}
        r, appels = self.jouer(
            "3-exporter-cours.js", {"skill": "S", "regles": "R", "py": "P", "cours": cours}, reponses
        )
        self.assertEqual(
            {cle: [x["cours"] for x in liste] for cle, liste in r.items()},
            {"termines": ["D/a"], "a_voir_avec_la_personne": ["D/b", "D/c"], "echecs": ["D/d", "D/e"]},
        )
        # Un agent en panne est relancé une fois.
        self.assertEqual(sum(a["label"] == "exporter e" for a in appels), 2)
        self.assertEqual({(a["modele"], a["effort"]) for a in appels}, {("sonnet", "high")})
        consignes = {a["label"]: a["consigne"] for a in appels}
        for present in (
            "Dossier final : F, avec --pdf-seul.",
            "Version : définitive.",
            "retire la phrase",
            "<regles> est R.",
        ):
            self.assertIn(present, consignes["exporter a"])
        for present in ("aucun, ne livre pas", "Version : provisoire."):
            self.assertIn(present, consignes["exporter b"])

    def test_titrer_un_agent_par_video(self):
        rendu = {
            "diapos": 9,
            "titrees": 9,
            "retirees": [],
            "pages": [],
            "captures": [],
            "a_decider": [],
            "signaler": [],
        }
        cours = [{"dossier": "D/a", "supports": ["X/s 1.pdf", "X/s2.pdf"]}, {"dossier": "D\\b", "supports": []}]
        cours.append({"dossier": "D/c", "supports": []})
        args = {"skill": "S", "py": "P", "cours": cours}
        r, appels = self.jouer(
            "1-titrer-diapos.js", args, {"titrer a": rendu, "titrer b": rendu, "titrer c": [None, None]}
        )
        # Une vidéo en panne est relancée une fois, puis n'arrête pas les autres.
        self.assertEqual(sorted(a["label"] for a in appels), ["titrer a", "titrer b", "titrer c", "titrer c"])
        self.assertEqual({(a["modele"], a["effort"]) for a in appels}, {("sonnet", "medium")})
        self.assertEqual(([t["cours"] for t in r["titres"]], r["echecs"]), (["D/a", "D\\b"], ["D/c"]))
        consignes = {a["label"]: a["consigne"] for a in appels}
        self.assertIn("Support projeté : X/s 1.pdf ; X/s2.pdf.", consignes["titrer a"])
        self.assertIn("Support projeté : aucun.", consignes["titrer b"])

    def test_titrer_ne_lit_rien_de_la_phase_2(self):
        r, appels = self.jouer(
            "1-titrer-diapos.js", {"skill": "S", "py": "P", "cours": [{"dossier": "D/a", "supports": []}]}
        )
        nom = "references/agents-des-workflows/1-titrer-les-diapos.md"
        self.assertIn(f"S/{nom}", appels[0]["consigne"])
        for texte in (appels[0]["consigne"], (SKILL / nom).read_text(encoding="utf-8")):
            for interdit in ("travail/", "<regles>", "transcription-brute", "etapes/", "segments"):
                self.assertNotIn(interdit, texte)

    def test_titrer_refuse_des_arguments_incomplets(self):
        bon = {"skill": "S", "py": "P", "cours": [{"dossier": "D", "supports": []}]}
        for faux in ({"py": ""}, {"skill": None}, {"cours": []}, {"cours": ["D"]}, {"cours": [{"dossier": "D"}]}):
            with self.subTest(faux), self.assertRaisesRegex(ValueError, "args attendus"):
                self.jouer("1-titrer-diapos.js", {**bon, **faux})

    def test_repartition_un_agent_par_groupe(self):
        def rendu(*cours):
            videos = [{"cours": c, "conforme": True, "morceaux": []} for c in cours]
            return {"videos": videos, "cours_reels": [], "signaler": []}

        groupes = [{"nom": n, "cours": [f"D/{n}1", f"D/{n}2"]} for n in "abc"]
        reponses = {"repérer a": rendu("D\\a1", "D/a2"), "repérer b": None, "repérer c": rendu("D/c1")}
        r, appels = self.jouer(
            "2a-repartir-cours.js", {"skill": "S", "regles": "R", "py": "P", "groupes": groupes}, reponses
        )
        # Un groupe en panne est relancé une fois, puis n'arrête pas les autres.
        self.assertEqual(sorted(a["label"] for a in appels), ["repérer a", "repérer b", "repérer b", "repérer c"])
        self.assertEqual({(a["modele"], a["effort"]) for a in appels}, {("opus", "medium")})
        self.assertEqual(r["echecs"], ["b"])
        # Une vidéo dont l'agent ne dit rien ne passe pas inaperçue.
        self.assertEqual([(g["nom"], g["oubliees"]) for g in r["groupes"]], [("a", []), ("c", ["D/c2"])])
        self.assertIn("D/a1\nD/a2", appels[0]["consigne"])
        self.assertIn("R/2a-reperer-les-cours.md", appels[0]["consigne"])
