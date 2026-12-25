"""Tests des workflows : joués dans Node avec de faux agents."""

import json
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
COURS = {"skill": "S", "regles": "R", "cours": "C", "parties": "## Une partie"}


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
        r, appels = self.jouer("texte.js", {**COURS, "lots": ["01", "02", "03", "04"]})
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
        r, _ = self.jouer("texte.js", {**COURS, "lots": ["01", "02", "03", "04"]}, pannes)
        self.assertEqual((r["a_rediger"], r["a_relire"]), (["02"], ["04"]))
        self.assertEqual(r["relectures"][0]["lots"], ["01", "03"])

    def test_texte_une_relecture_sans_opus_ne_compte_pas(self):
        r, _ = self.jouer("texte.js", {**COURS, "lots": ["01"]}, {"relire 01": "claude-sonnet"})
        self.assertEqual(r["a_relire"], ["01"])

    def test_texte_ne_redige_pas_deux_fois(self):
        r, appels = self.jouer("texte.js", {**COURS, "lots": ["01", "02"], "deja_rediges": ["01"]})
        self.assertEqual([a["label"] for a in appels], ["rédiger 02", "relire 01, 02"])
        self.assertEqual(r["a_relire"], [])

    def test_resume_relu_par_un_autre_agent(self):
        r, appels = self.jouer("resume.js", {**COURS, "lots": ["01", "02", "03", "04"]}, {"écrire 04": None})
        self.assertEqual(sorted(a["label"] for a in appels), ["relire 01, 02, 03", "écrire 01, 02, 03", "écrire 04"])
        self.assertEqual((r["a_ecrire"], r["a_relire"]), (["04"], []))

    def test_args_incomplets_refuses(self):
        for nom in ("repartition.js", "texte.js", "resume.js", "plusieurs-cours.js", "reprise.js"):
            for args in (json.dumps({**COURS, "lots": ["01"]}), {**COURS, "lots": []}):
                with self.assertRaisesRegex(ValueError, "args attendus"):
                    self.jouer(nom, args)

    def test_sans_les_regles_rien_ne_part(self):
        groupes = [{"nom": "a", "cours": ["D/a"]}]
        for nom, args in (
            ("repartition.js", {"py": "P", "groupes": groupes}),
            ("texte.js", {"cours": "C", "parties": "## Une partie", "lots": ["01"]}),
            ("resume.js", {"cours": "C", "lots": ["01"]}),
            ("plusieurs-cours.js", {"py": "P", "cours": ["D/a"]}),
            ("reprise.js", {"py": "P", "cours": [{"dossier": "D/a"}]}),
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
        "sources_externes": False,
        "parties": "## Une partie",
        "termes": "",
        "trous": ["12:00-12:40"],
    }

    def agents(self, nom, **prepare):
        return {
            f"préparer {nom}": {**self.PREPARE, **prepare},
            f"enquêter {nom}": {"deuxieme_lecture": "faite", "signaler": ["trou"]},
            f"finir {nom}": {"assemble": True, "points": 3, "signaler": ["dépassé"]},
        }

    def plusieurs(self, cours, reponses):
        return self.jouer("plusieurs-cours.js", {"skill": "S", "regles": "R", "py": "P", "cours": cours}, reponses)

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
            self.assertIn("<regles> est R.", a["consigne"], a["label"])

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
        controle = {"assemble": True, "points": 0, "pdf": "oui", "questions": [], "signaler": [], **controle}
        reponses = {
            "intégrer a": {"modifications": "m", "resumes_modifies": [], "questions": []},
            "contrôler a": controle,
            "produire a": {"pdf": "a.pdf", "livre": "F/a", "signaler": []},
        }
        args = {"skill": "S", "regles": "R", "py": "P", "cours": [{"dossier": "D/a", **cours}]}
        r, appels = self.jouer("reprise.js", args, reponses)
        return r, [(a["label"], a["modele"]) for a in appels], appels[-1]["consigne"]

    def test_reprise_jusqu_a_la_livraison(self):
        r, appels, consigne = self.reprendre({}, final="F", demandes="retire la phrase")
        self.assertEqual(appels, [("intégrer a", "opus"), ("contrôler a", "opus"), ("produire a", "sonnet")])
        self.assertEqual((r["termines"][0]["livre"], r["echecs"]), ("F/a", []))
        self.assertIn("Dossier final : F.", consigne)
        self.assertIn("retire la phrase", consigne)
        # Sans PDF, un point laissé ouvert n'empêche pas la livraison.
        self.assertEqual(len(self.reprendre({"points": 2, "pdf": "non"})[0]["termines"]), 1)

    def test_reprise_s_arrete_quand_la_personne_doit_agir(self):
        for controle in ({"points": 1}, {"questions": ["?"]}, {"questions": ["?"], "pdf": "non"}, {"pdf": "protégé"}):
            r, appels, _ = self.reprendre(controle)
            self.assertEqual((len(r["a_voir_avec_la_personne"]), len(appels)), (1, 2), controle)
        r, appels, _ = self.reprendre({"assemble": False, "signaler": ["erreur"]})
        self.assertEqual((r["echecs"][0]["raison"], len(appels)), ("pas assemblé : erreur", 2))

    def test_repartition_un_agent_par_groupe(self):
        def rendu(*cours):
            videos = [{"cours": c, "conforme": True, "morceaux": []} for c in cours]
            return {"videos": videos, "cours_reels": [], "signaler": []}

        groupes = [{"nom": n, "cours": [f"D/{n}1", f"D/{n}2"]} for n in "abc"]
        reponses = {"repérer a": rendu("D\\a1", "D/a2"), "repérer b": None, "repérer c": rendu("D/c1")}
        r, appels = self.jouer("repartition.js", {"skill": "S", "regles": "R", "py": "P", "groupes": groupes}, reponses)
        # Un groupe en panne est relancé une fois, puis n'arrête pas les autres.
        self.assertEqual(sorted(a["label"] for a in appels), ["repérer a", "repérer b", "repérer b", "repérer c"])
        self.assertEqual({(a["modele"], a["effort"]) for a in appels}, {("opus", "medium")})
        self.assertEqual(r["echecs"], ["b"])
        # Une vidéo dont l'agent ne dit rien ne passe pas inaperçue.
        self.assertEqual([(g["nom"], g["oubliees"]) for g in r["groupes"]], [("a", []), ("c", ["D/c2"])])
        self.assertIn("D/a1\nD/a2", appels[0]["consigne"])
        self.assertIn("R/2a-reperer-les-cours.md", appels[0]["consigne"])
