// Suivi de l'audio : diapo et passage qu'on entend, secondes entendues, position

import { quitter } from "./afficher-avancement.js";
import { $ } from "./elements-de-page.js";
import { envoyer } from "./enregistrer-corrections.js";
import { etat } from "./etat-partage-de-page.js";
import { audio } from "./lecteur-audio.js";
import { compter } from "./reperes-sur-la-barre.js";
import { hms } from "./afficher-durees.js";

let passage = null; // passage de la transcription qu'on entend

const enEdition = () => document.activeElement?.matches("textarea, [contenteditable=true], .point input");

// Secondes vraiment entendues : sauter une diapo ne doit pas la marquer écoutée.
let precedent = 0;

function noterEntendu(t) {
  const lu = t - precedent;
  if (etat.active?.entendu && !audio.paused && lu > 0 && lu < 5) {
    for (let s = Math.floor(precedent); s <= t; s++) etat.active.entendu.add(s);
  }
  precedent = t;
}

export function suivre() {
  const t = audio.currentTime;
  noterEntendu(t);
  compter();
  $("heure").textContent = hms(t);
  $("position").value = t;
  const blanc = etat.blancs.find((x) => x.debut <= t && t < x.fin);
  $("passer").hidden = !blanc || blanc.fin >= audio.duration;
  $("passer").textContent = blanc ? `Blanc : aller à ${hms(blanc.fin)}` : "";
  // Avant et après le cours, c'est le blanc qui est montré dans la liste, pas une diapo.
  const d = blanc?.lien ? blanc : etat.diapos.findLast((x) => x.debut <= t) || etat.diapos[0];
  if (d && d !== etat.active) {
    for (const e of document.querySelectorAll("nav .actif, article.actif")) e.classList.remove("actif");
    quitter(etat.active);
    etat.active = d;
    d.carte?.classList.add("actif");
    d.lien.classList.add("actif");
    if (!audio.paused && $("suivre").checked && !enEdition()) d.carte?.scrollIntoView({ block: "start" });
    // scrollIntoView déplacerait aussi la page : la liste défile seule.
    if (!d.lien.hidden) $("diapos").scrollTop = d.lien.offsetTop - $("diapos").clientHeight / 3;
  }
  const p = d?.passages?.findLast((x) => x.debut <= t && t < x.fin + 1) || null;
  if (p !== passage) {
    passage?.bouton.classList.remove("actif");
    p?.bouton.classList.add("actif");
    passage = p;
  }
}

audio.ontimeupdate = suivre;
audio.onseeked = suivre;
audio.onended = () => quitter(etat.active);
audio.onplay = audio.onpause = () => {
  document.body.classList.toggle("lit", !audio.paused);
  $("lire").setAttribute("aria-label", audio.paused ? "Lecture" : "Pause");
  if (audio.paused) noterPosition();
};

// Aller d'un doute à l'autre ne doit pas déplacer le repère d'une écoute complète.
const noterPosition = () => etat.seulsDoutes || envoyer("position", { position: audio.currentTime });
setInterval(() => audio.paused || noterPosition(), 15000);
