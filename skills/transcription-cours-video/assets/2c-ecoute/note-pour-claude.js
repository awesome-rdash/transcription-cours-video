// Note pour Claude : une précision ou une demande, écrite sous une diapo

import { el } from "./elements-de-page.js";
import { dire, envoyer } from "./enregistrer-corrections.js";

export function creerNote(d) {
  const zone = el("textarea", { spellcheck: true, lang: "fr", value: d.note, rows: 3 });
  zone.placeholder = "Une précision à ajouter au document, une demande… Claude la lira en reprenant tes retours.";
  zone.setAttribute("aria-label", `Note pour Claude, diapo ${d.n}`);
  const enregistrer = () => {
    clearTimeout(minuterie);
    d.note = zone.value.trim();
    envoyer("note" + d.n, { note: d.n, texte: d.note });
  };
  let minuterie;
  zone.oninput = () => {
    dire("…");
    clearTimeout(minuterie);
    minuterie = setTimeout(enregistrer, 700);
  };
  zone.onblur = () => {
    if (zone.value.trim() !== d.note) enregistrer();
  };
  return el("details", { className: "note", open: Boolean(d.note) }, el("summary", {}, "✎ Note pour Claude"), zone);
}
