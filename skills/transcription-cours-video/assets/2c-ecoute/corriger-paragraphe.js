// Un paragraphe : mis en forme, et corrigé sur place

import { creerChamp } from "./champ-de-correction.js";
import { el } from "./elements-de-page.js";
import { ecouter } from "./lecteur-audio.js";
import { enSecondes } from "./afficher-durees.js";

// `suivi` : ce que le bloc fait quand on ouvre, tape ou quitte.
export function creerParagraphe({ separateur, texte, html }, fleches, suivi) {
  const rendu = el("div", { className: "rendu", title: "Cliquer pour corriger" });
  rendu.innerHTML = html || "<p><br></p>";
  for (const b of rendu.querySelectorAll(".a-verifier")) {
    b.contentEditable = "false";
    b.onmousedown = (e) => e.preventDefault(); // écouter sans quitter ni ouvrir le texte
    b.onclick = () => ecouter(enSecondes(b.textContent.match(/[\d:]+$/)[0]) - 3);
  }
  const champ = creerChamp(rendu, texte);
  const { zone } = champ;
  let ouvert = false;
  zone.setAttribute("aria-label", "Paragraphe à corriger");
  zone.onfocus = () => {
    ouvert = suivi.ouvrir(champ);
    if (!ouvert) zone.blur();
  };
  zone.oninput = suivi.taper;
  zone.onblur = suivi.quitter;
  // Un gestionnaire « on… » qui rend false annule la touche : pas de forme courte ici.
  zone.addEventListener("keydown", (e) => {
    if (e.key === "Escape") zone.blur();
  });
  return {
    separateur,
    valeur: () => (ouvert ? champ.lire() : texte),
    ouvert: () => ouvert,
    actif: () => document.activeElement === zone,
    ouvrir: () => zone.focus({ preventScroll: true }),
    ligne: el(
      "div",
      { className: "paragraphe" },
      fleches.length ? el("div", { className: "fleches" }, ...fleches) : null,
      rendu,
      zone === rendu ? null : zone,
    ),
  };
}
