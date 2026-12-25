export const meta = {
  name: 'transcription-repartir-cours',
  description: 'Vidéos transcrites : ce que chacune contient vraiment, et les cours réels à en tirer',
  phases: [{ title: 'Repérer', detail: 'un agent par groupe de vidéos voisines, qui propose sans rien écrire', model: 'opus' }],
}

// Une fois les vidéos transcrites. Le contenu de `args` et la suite à donner au résultat : references/repartir-les-cours.md.
const { skill, regles, py, groupes } = args ?? {}
if (!skill || !regles || !py || !Array.isArray(groupes) || !groupes.length || !groupes.every(g => g?.nom && g.cours?.length)) {
  throw new Error('args attendus : {skill, regles, py, groupes: [{nom, cours: ["<dossier>", ...]}, ...]}, en objet JSON et non en texte')
}

const liste = items => ({ type: 'array', items })
const texte = description => ({ type: 'string', description })
const objet = properties => ({ type: 'object', properties, required: Object.keys(properties) })
const dossier = texte('le chemin du dossier de la vidéo, tel que reçu')
const REPERAGE = objet({
  videos: liste(objet({
    cours: dossier,
    conforme: { type: 'boolean', description: 'le titre affiché dit bien tout ce que la vidéo contient, et rien ne manque' },
    morceaux: liste(objet({ de: texte('h:mm:ss'), a: texte('h:mm:ss'), sujet: texte('le cours réel'), indice: texte('ce qui le montre') })),
  })),
  cours_reels: liste(objet({
    titre: texte('celui de sa diapo de titre, sinon celui que la plateforme lui donne'),
    extraits: liste(objet({ cours: dossier, debut: texte('h:mm:ss'), fin: texte('h:mm:ss, vide : jusqu’au bout') })),
    incertain: texte('ce que la personne doit vérifier, vide si rien'),
    manque: texte('début ou fin introuvable dans ces vidéos, vide si rien'),
  })),
  signaler: liste({ type: 'string' }),
})

const reperer = async g => {
  const prompt = `Repérer : les vidéos du groupe « ${g.nom} ». Lis en entier ta consigne : ${regles}/2a-reperer-les-cours.md.
<skill> est ${skill}. <py> est ${py}.
Vidéos, une par ligne :
${g.cours.join('\n')}`
  const options = { label: `repérer ${g.nom}`, phase: 'Repérer', model: 'opus', effort: 'medium', schema: REPERAGE }
  const essai = () => agent(prompt, options).catch(() => null)
  const r = (await essai()) ?? (await essai())
  if (!r) return { nom: g.nom, echec: true, oubliees: g.cours }
  const chemin = c => c.replaceAll('\\', '/')
  const vues = new Set(r.videos.map(v => chemin(v.cours)))
  return { nom: g.nom, ...r, oubliees: g.cours.filter(c => !vues.has(chemin(c))) }
}

const rendus = await parallel(groupes.map(g => () => reperer(g)))
const groupesRendus = rendus.map((r, i) => r ?? { nom: groupes[i].nom, echec: true, oubliees: groupes[i].cours })
return { groupes: groupesRendus.filter(g => !g.echec), echecs: groupesRendus.filter(g => g.echec).map(g => g.nom) }
