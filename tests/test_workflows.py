"""Tests des workflows : joués dans Node avec de faux agents."""

import json
import shutil
import subprocess
import unittest

from banc import SKILL

# Ce que l'outil Workflow fournit au script : args, agent, parallel, pipeline. Une erreur donne null.
BANC = """
const [source, args, pannes] = JSON.parse(require('fs').readFileSync(0, 'utf8'))
const appels = []
const agent = async (consigne, options) => {
  appels.push({ label: options.label, modele: options.model, consigne })
  if (options.label in pannes && !pannes[options.label]) throw new Error('panne')
  return { modele: pannes[options.label] ?? `claude-${options.model}`, rapport: options.label }
}
const parallel = fs => Promise.all(fs.map(f => Promise.resolve().then(f).catch(() => null)))
const pipeline = (items, ...etapes) => parallel(items.map((item, i) => async () => {
  let r = item
  for (const etape of etapes) r = await etape(r, item, i)
  return r
}))
const Script = Object.getPrototypeOf(async () => {}).constructor
new Script('args', 'agent', 'parallel', 'pipeline', source.replace('export const meta', 'const meta'))(
  args, agent, parallel, pipeline,
).then(resultat => console.log(JSON.stringify({ resultat, appels })), e => {
  console.error(e.message)
  process.exit(1)
})
"""
COURS = {"skill": "S", "cours": "C", "parties": "## Une partie"}


@unittest.skipUnless(shutil.which("node"), "Node absent")
class Workflows(unittest.TestCase):
    def jouer(self, nom, args, pannes=None):
        """pannes : nom d'un agent, puis None s'il échoue ou le modèle qui l'a remplacé."""
        source = (SKILL / "workflows" / nom).read_text(encoding="utf-8")
        self.assertTrue(source.startswith("export const meta = {"), nom)
        entree = json.dumps([source, args, pannes or {}])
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
        for nom in ("texte.js", "resume.js"):
            for args in (json.dumps({**COURS, "lots": ["01"]}), {**COURS, "lots": []}):
                with self.assertRaisesRegex(ValueError, "args attendus"):
                    self.jouer(nom, args)
