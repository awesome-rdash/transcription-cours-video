// Durées : secondes et heure affichée

export function hms(secondes) {
  const s = Math.floor(secondes || 0);
  const deux = (x) => String(x).padStart(2, "0");
  const minutes = deux(Math.floor((s % 3600) / 60));
  return (s >= 3600 ? Math.floor(s / 3600) + ":" : "") + minutes + ":" + deux(s % 60);
}

export const enSecondes = (heure) => heure.split(":").reduce((s, x) => s * 60 + Number(x), 0);
