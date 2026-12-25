// Points à trancher : un repère sur la barre, annoncé 5 s d'avance (secondes réelles, quelle que soit la vitesse).

import { $, el } from "./elements-de-page.js";
import { etat } from "./etat-partage-de-page.js";
import { audio, ecouter } from "./lecteur-audio.js";
import { hms } from "./afficher-durees.js";

let reperes = []; // points, dans l'ordre de l'audio

export function montrerReperes() {
  reperes = etat.diapos.flatMap((d) => d.points).sort((a, b) => a.t - b.t);
  for (const p of reperes) {
    const nom = `${p.type === "doute" ? "Doute" : "Écart"} à ${hms(p.t)}`;
    p.repere = el("button", { type: "button", title: nom, className: p.reponse ? "repondu" : "" });
    p.repere.setAttribute("aria-label", nom);
    p.repere.style.left = (100 * p.t) / audio.duration + "%";
    p.repere.onclick = () => ecouter(Math.max(p.t - 6, 0));
    $("doutes").append(p.repere);
  }
}

export function compter() {
  const t = audio.currentTime;
  const vitesse = audio.playbackRate;
  const p = reperes.find((x) => !x.reponse && x.t - t <= 5 * vitesse && t - x.t < 3);
  $("rebours").hidden = !p;
  if (!p) return;
  $("rebours").textContent = t < p.t ? Math.ceil((p.t - t) / vitesse) : p.type === "doute" ? "Doute" : "Écart";
  $("rebours").style.left = `calc(8px + (100% - 16px) * ${p.t / audio.duration})`;
}
