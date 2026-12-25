export const meta = {
  name: 'transcription-rediger-lots',
  description: 'Rédige chaque lot du cours avec Sonnet, puis le fait relire en entier par Opus',
  phases: [
    { title: 'Rédiger', detail: 'un agent par lot', model: 'sonnet' },
    { title: 'Relire', detail: 'un agent pour trois lots au plus', model: 'opus' },
  ],
}

// Rédaction, puis relecture complète. Le contenu de `args` et la suite à donner au résultat : etapes/2a-rediger-les-lots.md.
const { skill, regles, cours, lots, parties, niveau, termes = '', deja_rediges = [] } = args ?? {}
if (!skill || !regles || !cours || !Array.isArray(lots) || !lots.length || !parties) {
  throw new Error('args attendus : {skill, regles, cours, lots: ["01", ...], parties, niveau, ...}, en objet JSON et non en texte')
}
if (![1, 2, 3].includes(niveau)) throw new Error('niveau attendu : 1, 2 ou 3, celui du cours')

const RETOUR = {
  type: 'object',
  properties: {
    modele: { type: 'string', description: 'identifiant exact du modèle que tu es' },
    rapport: { type: 'string', description: 'ce que ta consigne demande de rendre, sinon les fichiers écrits' },
  },
  required: ['modele', 'rapport'],
}
const DOSSIER = `${cours}/travail/lots`
const CHEMINS = `Les chemins references/… partent de ${skill}, dont tu ne modifies aucun fichier. <regles> est ${regles}.
Images des diapos : les chemins images/… des lots partent de ${cours}.
Support du cours, s'il existe : ${cours}/sources/ressource.md.`

const rediger = n =>
  agent(
    `Rédige le lot ${DOSSIER}/${n}.md. Ta consigne commence dans ${regles}/2a-rediger-1-situer.md, qui dit quels fichiers lire ensuite, en entier et dans l'ordre.
${CHEMINS}
Grandes parties (##) du cours. Reprends chaque titre tel quel, sans « : diapos … », qui dit seulement où il se place :
${parties}
Termes du cours : ${termes || 'aucun donné'}
Écris seulement ${n}.redige.md et ${n}.corrections.jsonl, dans le dossier du lot.`,
    { label: `rédiger ${n}`, phase: 'Rédiger', model: 'sonnet', effort: 'high', schema: RETOUR },
  )

const relire = groupe =>
  agent(
    `Relis les lots ${groupe.join(', ')} de ${DOSSIER}, que tu n'as pas rédigés. Ta consigne : ${regles}/2b-relire-le-texte.md, à lire en entier d'abord.
${CHEMINS}
Sources externes : ${niveau === 3 ? 'activées' : 'désactivées'}.
D'autres agents travaillent sur les autres lots : ne modifie que les fichiers des tiens.`,
    { label: `relire ${groupe.join(', ')}`, phase: 'Relire', model: 'opus', effort: 'medium', schema: RETOUR },
  )

const groupes = []
for (let i = 0; i < lots.length; i += 3) groupes.push(lots.slice(i, i + 3))

// Chaque groupe avance seul : il est relu dès que ses lots sont rédigés, sans attendre les autres groupes.
const resultats = await pipeline(
  groupes,
  groupe => parallel(groupe.map(n => async () => (deja_rediges.includes(n) ? {} : rediger(n)))),
  async (redactions, groupe) => {
    const rediges = groupe.filter((_, i) => redactions[i])
    const relecture = rediges.length ? await relire(rediges).catch(() => null) : null
    // Un autre modèle peut remplacer Opus sans bruit : la relecture ne compte alors pas.
    const relu = /opus/i.test(relecture?.modele ?? '')
    return {
      a_rediger: groupe.filter(n => !rediges.includes(n)),
      a_relire: relu ? [] : rediges,
      redaction_modeles: redactions.map(r => r?.modele).filter(Boolean),
      relecture_modeles: relecture ? [relecture.modele] : [],
      relectures: relecture ? [{ lots: rediges, rapport: relecture.rapport }] : [],
    }
  },
)

const reunir = cle => resultats.flatMap(r => r[cle])
return {
  a_rediger: reunir('a_rediger'),
  a_relire: reunir('a_relire'),
  redaction_modeles: [...new Set(reunir('redaction_modeles'))],
  relecture_modeles: [...new Set(reunir('relecture_modeles'))],
  relectures: reunir('relectures'),
}
