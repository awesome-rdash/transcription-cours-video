export const meta = {
  name: 'transcription-exporter-cours',
  description: "Cours assemblés : écrit le dossier d'export et le PDF voulus, puis livre",
  phases: [{ title: 'Exporter', detail: 'un agent par cours', model: 'sonnet' }],
}

// PDF, dossier d'export et livraison de chaque cours. Le contenu de `args` et la suite à donner au résultat : etapes/3-exporter-le-cours.md.
const { skill, regles, py, cours } = args ?? {}
if (!skill || !regles || !py || !Array.isArray(cours) || !cours.length || !cours.every(c => c?.dossier)) {
  throw new Error('args attendus : {skill, regles, py, cours: [{dossier, final, pdf_seul, definitif, demandes}, ...]}, en objet JSON et non en texte')
}

const texte = { type: 'string' }
const properties = {
  etat: { type: 'string', enum: ['terminé', 'à trancher', 'mot de passe à taper', 'échec'] },
  raison: { type: 'string', description: 'le message du script, si etat est « à trancher » ou « échec » ; sinon vide' },
  export: texte,
  pdf: texte,
  livre: texte,
  signaler: { type: 'array', items: texte },
}
const EXPORTE = { type: 'object', properties, required: Object.keys(properties) }

const exporter = async c => {
  const prompt = `Exporte le cours ${c.dossier}. Lis en entier ${skill}/references/agents-des-workflows/regles-de-chaque-agent.md, puis ta consigne : ${skill}/references/agents-des-workflows/3-exporter-un-cours.md.
<skill> est ${skill}. <regles> est ${regles}. <py> est ${py}.
Dossier final : ${c.final || 'aucun, ne livre pas'}${c.pdf_seul ? ', avec --pdf-seul' : ''}.
Version : ${c.definitif ? 'définitive' : 'provisoire'}.
Demandes faites dans la conversation, déjà reportées, qui l'emportent sur travail/retours.md : ${c.demandes || 'aucune'}`
  const nom = c.dossier.split(/[\\/]/).filter(Boolean).pop()
  const options = { label: `exporter ${nom}`, phase: 'Exporter', model: 'sonnet', effort: 'high', schema: EXPORTE }
  const essai = () => agent(prompt, options).catch(() => null)
  const r = (await essai()) ?? (await essai())
  return { cours: c.dossier, ...(r ?? { etat: 'échec', raison: "« Exporter » n'a pas abouti" }) }
}

const bilans = await parallel(cours.map(c => () => exporter(c)))
const rendus = bilans.map((b, i) => b ?? { cours: cours[i].dossier, etat: 'échec', raison: 'arrêté' })
return {
  termines: rendus.filter(b => b.etat === 'terminé'),
  a_voir_avec_la_personne: rendus.filter(b => b.etat === 'à trancher' || b.etat === 'mot de passe à taper'),
  echecs: rendus.filter(b => b.etat === 'échec'),
}
