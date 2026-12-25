// Blancs : avant le cours, après, et les longues pauses

import { $, el } from "./elements-de-page.js";
import { etat } from "./etat-partage-de-page.js";
import { audio, ecouter } from "./lecteur-audio.js";
import { fermerListe } from "./liste-des-diapos.js";
import { hms } from "./afficher-durees.js";

const BLANC = 10; // secondes

function trouverBlancs() {
  const trouves = [];
  let fin = 0;
  for (const [debut, finPassage] of etat.diapos.flatMap((d) => d.segments)) {
    // On reprend un peu avant la parole, comme pour la première diapo.
    if (debut - fin >= BLANC) trouves.push({ debut: fin, fin: fin ? debut - 1 : etat.diapos[0].ecoute });
    fin = Math.max(fin, finPassage);
  }
  if (fin && audio.duration - fin >= BLANC) trouves.push({ debut: fin, fin: audio.duration });
  return trouves;
}

export function montrerBlancs() {
  etat.blancs = trouverBlancs();
  for (const b of etat.blancs) {
    const texte = `Blanc de ${hms(b.debut)} à ${hms(b.fin)}`;
    const zone = el("button", { type: "button", title: texte + " : rien de transcrit" });
    zone.setAttribute("aria-label", texte);
    zone.style.left = (100 * b.debut) / audio.duration + "%";
    zone.style.width = (100 * (b.fin - b.debut)) / audio.duration + "%";
    zone.onclick = () => ecouter(b.debut);
    $("blancs").append(zone);
    const avant = b.debut === 0;
    if (etat.seulsDoutes || (!avant && b.fin < audio.duration)) continue;
    b.lien = el("a", { href: "#", className: "blanc", title: "Rien de transcrit. Cliquer pour écouter." });
    b.lien.append(`${avant ? "Avant" : "Après"} le cours : ${texte.toLowerCase()}`);
    b.lien.onclick = (e) => {
      e.preventDefault();
      fermerListe();
      ecouter(b.debut);
    };
    $("diapos")[avant ? "prepend" : "append"](b.lien);
  }
}
