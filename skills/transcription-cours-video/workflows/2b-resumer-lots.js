export const meta = {
  name: 'transcription-resumer-lots',
  description: "Écrit le résumé d'après le texte relu, puis le fait relire par un autre agent",
  phases: [
    { title: 'Écrire', detail: 'un agent pour trois lots au plus', model: 'opus' },
    { title: 'Relire', detail: "un agent qui n'a pas écrit", model: 'opus' },
  ],
}

// Après la relecture complète. Le contenu de `args` et la suite à donner au résultat : etapes/2b-mener-la-relecture.md.
const { skill, regles, cours, lots } = args ?? {}
if (!skill || !regles || !cours || !Array.isArray(lots) || !lots.length) {
  throw new Error('args attendus : {skill, regles, cours, lots: ["01", ...]}, en objet JSON et non en texte')
}

const RETOUR = {
  type: 'object',
  properties: {
    modele: { type: 'string', description: 'identifiant exact du modèle que tu es' },
    rapport: { type: 'string', description: 'ce que ta consigne demande de rendre' },
  },
  required: ['modele', 'rapport'],
}

const lancer = (verbe, phase, consigne, groupe) =>
  agent(
    `${verbe} des lots ${groupe.join(', ')}, dans ${cours}/travail/lots. Ta consigne : ${consigne}, à lire en entier d'abord.
Les chemins references/… partent de ${skill}, dont tu ne modifies aucun fichier. <regles> est ${regles}.
D'autres agents travaillent sur les autres lots : ne modifie que les fichiers des tiens.`,
    { label: `${phase.toLowerCase()} ${groupe.join(', ')}`, phase, model: 'opus', effort: 'medium', schema: RETOUR },
  ).catch(() => null)

const groupes = []
for (let i = 0; i < lots.length; i += 3) groupes.push(lots.slice(i, i + 3))

const resultats = await pipeline(
  groupes,
  groupe => lancer('Écris le résumé', 'Écrire', `${regles}/2b-ecrire-le-resume.md`, groupe),
  async (ecrit, groupe) => {
    const relu = ecrit && (await lancer("Relis le résumé, que tu n'as pas écrit,", 'Relire', `${regles}/2b-relire-le-resume.md`, groupe))
    return { groupe, ecrit, relu }
  },
)

return {
  a_ecrire: resultats.filter(r => !r.ecrit).flatMap(r => r.groupe),
  a_relire: resultats.filter(r => r.ecrit && !r.relu).flatMap(r => r.groupe),
  resume_modeles: [...new Set(resultats.filter(r => r.ecrit).map(r => r.ecrit.modele))],
  relectures: resultats.filter(r => r.relu).map(r => ({ lots: r.groupe, rapport: r.relu.rapport })),
}
