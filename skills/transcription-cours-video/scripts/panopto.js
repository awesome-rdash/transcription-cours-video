// À exécuter dans la page Panopto d'une vidéo ouverte par l'utilisateur.
// Ajoute un bouton qui copie de quoi récupérer l'audio, les images et le texte des diapos.
// Les adresses sont signées : elles vont dans le presse-papiers, jamais dans le résultat.
const id = new URLSearchParams(location.search).get('id');
const reponse = await fetch('/Panopto/Pages/Viewer/DeliveryInfo.aspx', { method: 'POST', body: new URLSearchParams({ deliveryId: id, isEmbed: 'false', responseType: 'json' }) });
const L = (await reponse.json()).Delivery;
if (!L) throw new Error('accès refusé par Panopto');
const flux = tag => L.Streams.filter(s => s.Tag.toUpperCase() === tag);
// Un cours monté a des vidéos décalées par rapport à l'audio : [début dans le cours, début dans la vidéo, fin dans le cours].
const segments = s => s.RelativeSegments?.length
  ? s.RelativeSegments.map(g => [g.RelativeStart, g.Start, g.RelativeStart + g.End - g.Start])
  : [[s.RelativeStart, 0, s.RelativeEnd]];
// Diapos, sinon écran, sinon vidéo principale ; une deuxième vidéo seulement si elle montre un moment de plus.
const vu = new Set(), videos = [];
for (const s of [flux('OBJECT'), flux('SCREEN'), flux('DV')].find(x => x.length) || []) {
  const neuf = [];
  for (const [a, , b] of segments(s)) for (let t = Math.ceil(a / 10); t * 10 < b; t++) if (!vu.has(t)) neuf.push(t);
  if (neuf.length > 6) { neuf.forEach(t => vu.add(t)); videos.push({ url: s.StreamUrl, segments: segments(s) }); }
}
const paquet = JSON.stringify({
  audio: (flux('AUDIO')[0] || flux('DV')[0] || L.Streams[0]).StreamUrl,
  videos,
  diapos: (L.Timestamps || []).map(t => ({ t: t.Time, titre: t.Caption || '', texte: t.Data || '' })),
});
document.getElementById('copie-transcription')?.remove();
const bouton = document.createElement('button');
bouton.id = 'copie-transcription';
bouton.textContent = 'Copier pour la transcription';
bouton.style = 'position:fixed;top:80px;left:20px;z-index:2147483647;padding:16px;font-size:18px;background:#fff;color:#000;border:2px solid #000';
bouton.onclick = () => navigator.clipboard.writeText(paquet).then(() => { bouton.textContent = 'Copié'; }, e => { bouton.textContent = 'Échec : ' + e.name; });
document.body.append(bouton);
// SessionStartTime compte les secondes depuis 1601.
({ titre: L.SessionName, resume: (L.SessionAbstract || '').slice(0, 200), dossier: L.SessionGroupLongName, date: new Date((L.SessionStartTime - 11644473600) * 1000).toISOString().slice(0, 10), duree: Math.round(L.Duration), videos: videos.length, diapos: (L.Timestamps || []).length, sousTitres: L.HasCaptions });
