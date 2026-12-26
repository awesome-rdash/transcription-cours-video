export const meta = {
  name: 'transcription-dater-paragraphes',
  description: 'Note quand chaque paragraphe du texte relu est dit, pour que le site le suive pendant l’écoute',
  phases: [{ title: 'Dater', detail: 'un agent pour trois lots au plus', model: 'sonnet' }],
}

// Une fois le texte relu et corrigé. Le contenu de `args` et la suite à donner au résultat : etapes/2b-mener-la-relecture.md.
const { skill, py, cours, lots } = args ?? {}
if (!skill || !py || !cours || !Array.isArray(lots) || !lots.length) {
  throw new Error('args attendus : {skill, py, cours, lots: ["01", ...]}, en objet JSON et non en texte')
}

const textes = { type: 'array', items: { type: 'string' } }
const RETOUR = {
  type: 'object',
  properties: { enregistres: { ...textes, description: 'numéros des lots, « 01 », « 02 »…' }, signaler: textes },
  required: ['enregistres', 'signaler'],
}

const groupes = []
for (let i = 0; i < lots.length; i += 3) groupes.push(lots.slice(i, i + 3))

const rendus = await parallel(
  groupes.map(groupe => () =>
    agent(
      `Date les lots ${groupe.join(', ')} du cours ${cours}. Ta consigne : ${skill}/references/agents-des-workflows/2b-dater-les-paragraphes.md, à lire en entier d'abord.
<skill> est ${skill}. <py> est ${py}.
D'autres agents datent les autres lots : ne touche qu'aux tiens.`,
      { label: `dater ${groupe.join(', ')}`, phase: 'Dater', model: 'sonnet', effort: 'medium', schema: RETOUR },
    ),
  ),
)

const enregistres = rendus.flatMap(r => r?.enregistres ?? [])
return { a_dater: lots.filter(n => !enregistres.includes(n)), signaler: rendus.flatMap(r => r?.signaler ?? []) }
