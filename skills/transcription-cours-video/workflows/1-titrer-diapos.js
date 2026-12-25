export const meta = {
  name: 'transcription-titrer-diapos',
  description: 'Diapos extraites : pose les pages du support, donne les titres et retire les images qui ne sont pas des diapos',
  phases: [{ title: 'Titrer', detail: 'un agent par vidéo', model: 'sonnet' }],
}

// Avant la rédaction. Le contenu de `args` et la suite à donner au résultat : etapes/1-extraire-les-diapos.md.
const { skill, py, cours } = args ?? {}
if (!skill || !py || !Array.isArray(cours) || !cours.length || !cours.every(c => c?.dossier && Array.isArray(c.supports))) {
  throw new Error('args attendus : {skill, py, cours: [{dossier, supports: ["<fichier>", ...]}, ...]}, en objet JSON et non en texte ; supports vide s’il n’y en a pas')
}

const liste = (items, description) => ({ type: 'array', items, description })
const entier = description => ({ type: 'integer', description })
const texte = description => ({ type: 'string', description })
const objet = properties => ({ type: 'object', properties, required: Object.keys(properties) })
const n = entier('numéro de la diapo, après les retraits')
const TITRE = objet({
  diapos: entier('nombre de diapos à la fin'),
  titrees: entier('nombre de diapos qui ont un titre à la fin'),
  retirees: liste(entier('numéro de la diapo, avant les retraits'), "images qui n'étaient pas des diapos"),
  pages: liste(n, 'diapos montrées avec la page du support'),
  captures: liste(n, 'diapos qui gardent la capture alors qu’une page était proposée'),
  a_decider: liste(objet({ n, raison: texte('ce qui diffère, en une phrase') }), 'choix que la personne doit faire'),
  signaler: liste(texte('un point, en une phrase')),
})

const titrer = async c => {
  const prompt = `Titrer les diapos de ${c.dossier}. Lis en entier ta consigne : ${skill}/references/agents-des-workflows/1-titrer-les-diapos.md.
<cours> est ${c.dossier}. <skill> est ${skill}. <py> est ${py}.
Support projeté : ${c.supports.length ? c.supports.join(' ; ') : 'aucun'}.`
  const nom = c.dossier.split(/[\\/]/).filter(Boolean).pop()
  const options = { label: `titrer ${nom}`, phase: 'Titrer', model: 'sonnet', effort: 'medium', schema: TITRE }
  const essai = () => agent(prompt, options).catch(() => null)
  return { cours: c.dossier, ...((await essai()) ?? (await essai()) ?? { echec: true }) }
}

const rendus = await parallel(cours.map(c => () => titrer(c)))
const bilans = rendus.map((r, i) => r ?? { cours: cours[i].dossier, echec: true })
return { titres: bilans.filter(b => !b.echec), echecs: bilans.filter(b => b.echec).map(b => b.cours) }
