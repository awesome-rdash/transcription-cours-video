export const meta = {
  name: 'transcription-produire-texte-du-cours',
  description: 'Plusieurs cours transcrits, chacun mené de la rédaction au texte assemblé, prêt à écouter',
  phases: [
    { title: 'Préparer', detail: 'découpage, plan, termes, ce qui est déjà fait', model: 'sonnet' },
    { title: 'Enquêter', detail: 'contrôles, sources externes, deuxième lecture', model: 'sonnet' },
    { title: 'Finir', detail: 'passages signalés, assemblage', model: 'sonnet' },
  ],
}

// De la rédaction à l'assemblage, pour chaque cours. Le contenu de `args` et la suite à donner au résultat : references/plusieurs-cours.md.
const { skill, regles, py, cours, niveau, deuxieme_lecture = true } = args ?? {}
if (!skill || !regles || !py || !Array.isArray(cours) || !cours.length || !cours.every(c => typeof c === 'string')) {
  throw new Error('args attendus : {skill, regles, py, cours: ["<dossier du cours>", ...]}, en objet JSON et non en texte')
}
if (niveau !== undefined && ![1, 2, 3].includes(niveau)) throw new Error('niveau attendu : 1, 2 ou 3 ; sans lui, chaque cours garde le sien')

const textes = { type: 'array', items: { type: 'string' } }
const objet = properties => ({ type: 'object', properties, required: Object.keys(properties) })
const PREPARE = objet({
  etat: { type: 'string', enum: ['à faire', 'déjà fini', 'impossible'] },
  raison: { type: 'string', description: 'pourquoi c’est impossible, sinon vide' },
  lots: textes,
  rediges: textes,
  relu: { type: 'boolean' },
  resumes: textes,
  niveau: { type: 'integer', enum: [1, 2, 3] },
  parties: { type: 'string' },
  termes: { type: 'string' },
  trous: textes,
})
const ENQUETE = objet({
  deuxieme_lecture: { type: 'string', enum: ['faite', 'rien à relire', 'à faire'] },
  signaler: textes,
})
const FIN = objet({ assemble: { type: 'boolean' }, points: { type: 'integer' }, signaler: textes })

const nom = c => c.split(/[\\/]/).filter(Boolean).pop()

// Un agent sans réponse est relancé une fois ; ensuite, le cours s'arrête là et les autres continuent.
const faire = async (phase, consigne, c, schema, suite = '') => {
  const prompt = `${phase} : le cours ${c}. Lis en entier ${skill}/references/agents-des-workflows/regles-de-chaque-agent.md, puis ta consigne : ${skill}/references/agents-des-workflows/${consigne}.
<skill> est ${skill}. <regles> est ${regles}. <py> est ${py}.
${suite}`
  const options = { label: `${phase.toLowerCase()} ${nom(c)}`, phase, model: 'sonnet', effort: 'high', schema }
  const essai = () => agent(prompt, options).catch(() => null)
  const r = (await essai()) ?? (await essai())
  if (!r) throw new Error(`« ${phase} » n'a pas abouti`)
  return r
}

const rediger = async (c, p) => {
  const bilan = { redaction_modeles: [], relecture_modeles: [], relectures: [] }
  let lots = p.lots
  let deja_rediges = p.rediges
  for (let essai = 0; essai < 2 && lots.length; essai++) {
    const { parties, termes, niveau } = p
    const envoi = { skill, regles, cours: c, lots, parties, termes, niveau, deja_rediges }
    const r = await workflow({ scriptPath: `${skill}/workflows/2-rediger-lots.js` }, envoi)
    for (const cle in bilan) bilan[cle].push(...r[cle])
    lots = [...r.a_rediger, ...r.a_relire].sort()
    deja_rediges = r.a_relire
  }
  if (lots.length) throw new Error(`lots sans texte ou sans relecture par Opus : ${lots.join(', ')}`)
  return bilan
}

const resumer = async (c, p) => {
  const bilan = { resume_modeles: [], relectures: [] }
  let lots = p.lots.filter(n => !p.resumes.includes(n))
  for (let essai = 0; essai < 2 && lots.length; essai++) {
    const r = await workflow({ scriptPath: `${skill}/workflows/2b-resumer-lots.js` }, { skill, regles, cours: c, lots })
    for (const cle in bilan) bilan[cle].push(...r[cle])
    lots = [...r.a_ecrire, ...r.a_relire].sort()
  }
  if (lots.length) throw new Error(`lots sans résumé relu : ${lots.join(', ')}`)
  return bilan
}

// Des heures manquantes ne retiennent pas le cours : seul le site s'en sert.
const dater = async (c, p) => {
  let lots = p.lots
  const signaler = []
  for (let essai = 0; essai < 2 && lots.length; essai++) {
    const r = await workflow({ scriptPath: `${skill}/workflows/2b-dater-paragraphes.js` }, { skill, py, cours: c, lots }).catch(() => null)
    signaler.push(...(r?.signaler ?? []))
    lots = r ? r.a_dater : lots
  }
  return lots.length ? [...signaler, `heures des paragraphes pas notées, lots ${lots.join(', ')}`] : signaler
}

// `rendu` se remplit en route : un cours en échec garde ce qui était à signaler.
const traiter = async (c, rendu) => {
  const p = await faire('Préparer', '2a-preparer-la-redaction.md', c, PREPARE, `Niveau de relecture demandé : ${niveau ?? 'aucun, garder celui du cours'}.`)
  p.niveau = niveau ?? p.niveau
  if (p.etat === 'déjà fini') return { ...rendu, etat: p.etat }
  if (p.etat === 'impossible' || !p.lots.length) throw new Error(p.raison || 'aucun lot')
  // Sans relecture complète par Opus, rien ne continue : rediger() lève une erreur.
  if (!p.relu) {
    const texte = await rediger(c, p)
    const enquete = await faire('Enquêter', '2b-enqueter-apres-relecture.md', c, ENQUETE, `Sources externes : ${p.niveau === 3 ? 'activées' : 'désactivées'}.
Deuxième lecture par Whisper : ${deuxieme_lecture ? 'à faire' : "interdite pour l'instant, ne lance pas 2b-reecouter-passages.py"}.
Trous relevés dans la transcription : ${p.trous.join(' ; ') || 'aucun'}
Ce que le workflow a fait : ${JSON.stringify(texte)}`)
    rendu.deuxieme_lecture = enquete.deuxieme_lecture
    rendu.signaler.push(...enquete.signaler)
  }
  // Le texte est fini : le résumer et le dater n'y touchent pas, donc en même temps.
  const [resume, heures] = await Promise.all([resumer(c, p), dater(c, p)])
  rendu.signaler.push(...heures)
  const fin = await faire('Finir', '2b-finir-la-relecture.md', c, FIN, `Ce que le workflow du résumé a fait : ${JSON.stringify(resume)}`)
  if (!fin.assemble) throw new Error(`pas assemblé : ${fin.signaler.join(' ; ')}`)
  return { ...rendu, etat: 'prêt', points: fin.points, signaler: [...rendu.signaler, ...fin.signaler] }
}

const liste = [...new Set(cours)]
const bilans = await parallel(
  liste.map(c => () => {
    const rendu = { cours: c, signaler: [] }
    return traiter(c, rendu).catch(e => ({ ...rendu, etat: 'échec', raison: e.message }))
  }),
)
const rendus = bilans.map((b, i) => b ?? { cours: liste[i], etat: 'échec', raison: 'arrêté' })
log(`${rendus.filter(b => b.etat !== 'échec').length} cours sur ${liste.length}`)
return {
  prets: rendus.filter(b => b.etat === 'prêt'),
  deja_finis: rendus.filter(b => b.etat === 'déjà fini').map(b => b.cours),
  echecs: rendus.filter(b => b.etat === 'échec'),
}
