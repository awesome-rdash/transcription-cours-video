export const meta = {
  name: 'transcription-reprise',
  description: 'Cours écoutés : reporte les retours de la personne, contrôle, puis fait le PDF et livre',
  phases: [
    { title: 'Intégrer', detail: 'les retours de la personne, dans le texte et le résumé', model: 'opus' },
    { title: 'Contrôler', detail: "un agent qui n'a pas intégré", model: 'opus' },
    { title: 'Produire', detail: 'PDF et livraison, si plus rien ne reste à trancher', model: 'sonnet' },
  ],
}

// Étapes 6b à 8 de chaque cours. Le contenu de `args` et la suite à donner au résultat : references/ecouter-sans-claude.md.
const { skill, regles, py, cours } = args ?? {}
if (!skill || !regles || !py || !Array.isArray(cours) || !cours.length || !cours.every(c => c?.dossier)) {
  throw new Error('args attendus : {skill, regles, py, cours: [{dossier, final, pdf_seul, demandes}, ...]}, en objet JSON et non en texte')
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
  pdf: { type: 'string', enum: ['non', 'oui', 'protégé'] },
  questions: textes,
  signaler: textes,
})
const PRODUIT = objet({ pdf: { type: 'string' }, livre: { type: 'string' }, signaler: textes })

const nom = c => c.split(/[\\/]/).filter(Boolean).pop()

const faire = async (phase, consigne, { dossier }, schema, model, effort, suite) => {
  const prompt = `${phase} : le cours ${dossier}. Lis en entier ${skill}/references/plusieurs-cours/regles.md, puis ta consigne : ${skill}/references/plusieurs-cours/${consigne}.
<skill> est ${skill}. <regles> est ${regles}. <py> est ${py}.
${suite}`
  const options = { label: `${phase.toLowerCase()} ${nom(dossier)}`, phase, model, effort, schema }
  const essai = () => agent(prompt, options).catch(() => null)
  const r = (await essai()) ?? (await essai())
  if (!r) throw new Error(`« ${phase} » n'a pas abouti`)
  return r
}

const traiter = async c => {
  const integre = await faire('Intégrer', 'integrer.md', c, INTEGRE, 'opus', 'medium', `Demandes faites dans la conversation : ${c.demandes || 'aucune'}`)
  const controle = await faire('Contrôler', 'controler.md', c, CONTROLE, 'opus', 'medium', `Demandes faites dans la conversation : ${c.demandes || 'aucune'}
Ce que l'agent qui a intégré rend : ${JSON.stringify(integre)}`)
  if (!controle.assemble) throw new Error(`pas assemblé : ${controle.signaler.join(' ; ')}`)
  const bilan = { cours: c.dossier, points: controle.points, questions: controle.questions, signaler: controle.signaler }
  // La personne tranche d'abord, et c'est elle qui tape un mot de passe. Sans PDF, un point peut rester ouvert.
  if ((controle.points && controle.pdf !== 'non') || controle.questions.length) return { ...bilan, etat: 'à trancher' }
  if (controle.pdf === 'protégé') return { ...bilan, etat: 'mot de passe à taper' }
  const produit = await faire('Produire', 'produire.md', c, PRODUIT, 'sonnet', 'high', `PDF voulu : ${controle.pdf}.
Dossier final : ${c.final || 'aucun, ne livre pas'}${c.pdf_seul ? ', avec --pdf-seul' : ''}.
Demandes faites dans la conversation, déjà reportées, qui l'emportent sur travail/retours.md : ${c.demandes || 'aucune'}`)
  return { ...bilan, etat: 'terminé', ...produit, signaler: [...controle.signaler, ...produit.signaler] }
}

const bilans = await parallel(cours.map(c => () => traiter(c).catch(e => ({ cours: c.dossier, etat: 'échec', raison: e.message }))))
const rendus = bilans.map((b, i) => b ?? { cours: cours[i].dossier, etat: 'échec', raison: 'arrêté' })
return {
  termines: rendus.filter(b => b.etat === 'terminé'),
  a_voir_avec_la_personne: rendus.filter(b => b.etat === 'à trancher' || b.etat === 'mot de passe à taper'),
  echecs: rendus.filter(b => b.etat === 'échec'),
}
