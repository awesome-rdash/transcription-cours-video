export const meta = {
  name: 'transcription-reprendre-cours',
  description: 'Cours écoutés : reporte les retours de la personne dans le texte et le résumé, puis contrôle et assemble',
  phases: [
    { title: 'Intégrer', detail: 'les retours de la personne, dans le texte et le résumé', model: 'opus' },
    { title: 'Contrôler', detail: "un agent qui n'a pas intégré", model: 'opus' },
  ],
}

// Retours intégrés, puis contrôlés, pour chaque cours. Le contenu de `args` et la suite à donner au résultat : references/ecouter-sans-claude.md.
const { skill, regles, py, cours } = args ?? {}
if (!skill || !regles || !py || !Array.isArray(cours) || !cours.length || !cours.every(c => c?.dossier)) {
  throw new Error('args attendus : {skill, regles, py, cours: [{dossier, demandes}, ...]}, en objet JSON et non en texte')
}

const textes = { type: 'array', items: { type: 'string' } }
const objet = properties => ({ type: 'object', properties, required: Object.keys(properties) })
const INTEGRE = objet({
  modifications: { type: 'string', description: 'la liste que ta consigne demande de rendre' },
  resumes_modifies: textes,
  questions: textes,
})
const CONTROLE = objet({
  assemble: { type: 'boolean' },
  points: { type: 'integer' },
  questions: textes,
  signaler: textes,
})

const nom = c => c.split(/[\\/]/).filter(Boolean).pop()

const faire = async (phase, consigne, { dossier }, schema, model, effort, suite) => {
  const prompt = `${phase} : le cours ${dossier}. Lis en entier ${skill}/references/agents-des-workflows/regles-de-chaque-agent.md, puis ta consigne : ${skill}/references/agents-des-workflows/${consigne}.
<skill> est ${skill}. <regles> est ${regles}. <py> est ${py}.
${suite}`
  const options = { label: `${phase.toLowerCase()} ${nom(dossier)}`, phase, model, effort, schema }
  const essai = () => agent(prompt, options).catch(() => null)
  const r = (await essai()) ?? (await essai())
  if (!r) throw new Error(`« ${phase} » n'a pas abouti`)
  return r
}

const traiter = async c => {
  const integre = await faire('Intégrer', '2c-integrer-une-ecoute.md', c, INTEGRE, 'opus', 'medium', `Demandes faites dans la conversation : ${c.demandes || 'aucune'}`)
  const controle = await faire('Contrôler', '2c-controler-apres-integration.md', c, CONTROLE, 'opus', 'medium', `Demandes faites dans la conversation : ${c.demandes || 'aucune'}
Ce que l'agent qui a intégré rend : ${JSON.stringify(integre)}`)
  if (!controle.assemble) throw new Error(`pas assemblé : ${controle.signaler.join(' ; ')}`)
  // Un point peut rester ouvert : l'orchestrateur sait si la personne veut trancher d'abord.
  const etat = controle.points || controle.questions.length ? 'à trancher' : 'prêt'
  return { cours: c.dossier, etat, points: controle.points, questions: controle.questions, signaler: controle.signaler }
}

const bilans = await parallel(cours.map(c => () => traiter(c).catch(e => ({ cours: c.dossier, etat: 'échec', raison: e.message }))))
const rendus = bilans.map((b, i) => b ?? { cours: cours[i].dossier, etat: 'échec', raison: 'arrêté' })
return {
  prets: rendus.filter(b => b.etat === 'prêt'),
  a_voir_avec_la_personne: rendus.filter(b => b.etat === 'à trancher'),
  echecs: rendus.filter(b => b.etat === 'échec'),
}
