// Avancement : ce qui est fait et ce qui reste, diapo par diapo

import { $, el } from "./elements-de-page.js";
import { envoyer } from "./enregistrer-corrections.js";
import { etat } from "./etat-partage-de-page.js";
import { compter } from "./reperes-sur-la-barre.js";

const faite = (d) => (etat.seulsDoutes ? d.points.every((p) => p.reponse) : d.ecoutee);

export function marquer(d) {
  const ouverts = d.points.filter((p) => !p.reponse).length;
  const signes = d.lien.querySelector(".signes");
  signes.replaceChildren(
    ouverts ? el("span", { className: "ouvert", title: `${ouverts} point(s) à trancher` }, "⚠\ufe0e ") : "",
    faite(d) ? el("span", { className: "fait", title: etat.seulsDoutes ? "Tout est répondu" : "Écoutée" }, "✓") : "",
  );
  d.coche.checked = d.ecoutee;
  for (const p of d.points) p.repere?.classList.toggle("repondu", Boolean(p.reponse));
  compter();
  for (const e of [d.lien, d.carte]) {
    e.classList.remove("vert", "orange", "rouge");
    e.classList.add(faite(d) ? "vert" : ouverts ? "rouge" : "orange");
  }
  const aFaire = etat.diapos.filter((x) => !x.lien.hidden);
  $("barre").style.width = (100 * aFaire.filter(faite).length) / aFaire.length + "%";
}

export function cocher(d, ecoutee) {
  d.ecoutee = ecoutee;
  if (!ecoutee) d.entendu.clear(); // décochée : il faudra la réécouter pour la cocher seule
  marquer(d);
  envoyer("diapo" + d.n, { diapo: d.n, ecoutee });
}

export function quitter(d) {
  if (!$("auto").checked || !d?.entendu || d.ecoutee) return;
  const parole = d.segments.flatMap(([debut, fin]) => {
    const premiere = Math.ceil(debut);
    return Array.from({ length: Math.max(Math.floor(fin) - premiere, 0) }, (_, i) => premiere + i);
  });
  const entendues = parole.filter((s) => d.entendu.has(s)).length;
  if (d.entendu.size && entendues >= 0.8 * parole.length) cocher(d, true);
}
