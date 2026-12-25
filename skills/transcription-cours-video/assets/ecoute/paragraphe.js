// Un paragraphe : mis en forme, puis corrigé sur place quand on clique dessus

import { el } from "./dom.js";
import { ecouter } from "./lecteur.js";
import { enSecondes } from "./temps.js";

// `suivi` : ce que le bloc fait quand on ouvre, tape ou quitte.
export function creerParagraphe({ separateur, texte, html }, fleches, suivi) {
  const rendu = el("div", { className: "rendu", tabIndex: 0, title: "Cliquer pour corriger" });
  rendu.setAttribute("role", "button");
  rendu.innerHTML = html;
  for (const b of rendu.querySelectorAll(".a-verifier")) {
    b.onclick = (e) => {
      e.stopPropagation();
      ecouter(enSecondes(b.textContent.match(/[\d:]+$/)[0]) - 3);
    };
  }
  const zone = el("textarea", { spellcheck: true, lang: "fr", value: texte });
  zone.setAttribute("aria-label", "Paragraphe à corriger");
  const outil = (nom, titre, action) => {
    const b = el("button", { type: "button", title: titre }, nom);
    b.onmousedown = (e) => e.preventDefault(); // garde la sélection
    b.onclick = action;
    return b;
  };
  const inserer = (avant, apres = "") => {
    const choisi = zone.value.slice(zone.selectionStart, zone.selectionEnd);
    zone.setRangeText(avant + choisi + apres, zone.selectionStart, zone.selectionEnd, "end");
    if (!choisi && apres) zone.selectionEnd = zone.selectionStart -= apres.length;
    zone.oninput();
  };
  // Le curseur peut être dans un autre paragraphe ouvert : tous se referment ensemble.
  const valider = outil("Terminé", "Fermer le paragraphe (Échap)", () => document.activeElement?.blur());
  valider.className = "principal";
  const outils = el(
    "div",
    { className: "outils" },
    outil("Gras", "Mettre la sélection en gras", () => inserer("**", "**")),
    outil("🗣 Oral", "Ce qui suit n'est dit qu'à l'oral", () => inserer("🗣 ")),
    outil("Inaudible", "Passage impossible à comprendre", () => inserer("*(inaudible)*")),
    valider,
  );
  const edition = el("div", { className: "edition", hidden: true }, zone, outils);
  const ajuster = () => {
    zone.style.height = "auto";
    zone.style.height = zone.scrollHeight + 4 + "px";
  };
  const ouvrir = () => {
    if (!edition.hidden || !suivi.ouvrir()) return;
    rendu.hidden = true;
    edition.hidden = false;
    ajuster();
    zone.focus({ preventScroll: true });
  };
  zone.oninput = () => {
    ajuster();
    suivi.taper();
  };
  zone.onblur = suivi.quitter;
  // Un gestionnaire « on… » qui rend false annule la touche : pas de forme courte ici.
  zone.addEventListener("keydown", (e) => {
    if (e.key === "Escape") zone.blur();
  });
  rendu.onclick = (e) => e.target.closest("a") || getSelection().toString() || ouvrir();
  rendu.onkeydown = (e) => {
    if (e.target !== rendu || (e.key !== "Enter" && e.key !== " ")) return;
    e.preventDefault();
    ouvrir();
  };
  return {
    separateur,
    ouvrir,
    valeur: () => (edition.hidden ? texte : zone.value.trimEnd()),
    ouvert: () => !edition.hidden,
    actif: () => document.activeElement === zone,
    ligne: el("div", { className: "paragraphe" }, rendu, edition, fleches.length ? el("div", { className: "fleches" }, ...fleches) : null),
  };
}
