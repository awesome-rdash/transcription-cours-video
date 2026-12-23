// Texte d'une diapo

import { el } from "./dom.js";
import { attente, dire, envoyer, refuses } from "./enregistrement.js";
import { ecouter } from "./lecteur.js";
import { enSecondes } from "./temps.js";

export function creerBloc(bloc) {
  const rendu = el("div", { className: "rendu", tabIndex: 0, title: "Cliquer pour corriger" });
  rendu.setAttribute("role", "button");
  const zone = el("textarea", { spellcheck: true, lang: "fr" });
  zone.setAttribute("aria-label", "Texte à corriger");
  const outil = (texte, titre, action) => {
    const b = el("button", { type: "button", title: titre }, texte);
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
  const valider = outil("Terminé", "Fermer le texte (Échap)", () => zone.blur());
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
  const annuler = el("button", { type: "button" }, "Revenir au texte d'avant");
  const modifie = el("div", { className: "modifie" }, "Modifié", annuler);

  const afficher = (html) => {
    rendu.innerHTML = html || "Rien n'est écrit pour cette diapo. Cliquer pour ajouter du texte.";
    rendu.classList.toggle("vide", !html);
    for (const b of rendu.querySelectorAll(".a-verifier")) {
      b.onclick = (e) => {
        e.stopPropagation();
        ecouter(enSecondes(b.textContent.match(/[\d:]+$/)[0]) - 3);
      };
    }
    modifie.hidden = bloc.texte === bloc.avant;
  };
  const ajuster = () => {
    zone.style.height = "auto";
    zone.style.height = zone.scrollHeight + 4 + "px";
  };
  const enregistrer = () => {
    const texte = zone.value.trim();
    envoyer(bloc.id, { bloc: bloc.id, texte }, (recu) => {
      bloc.texte = texte;
      afficher(recu.html);
      if (document.activeElement !== zone) fermer();
    });
  };
  const fermer = () => {
    rendu.hidden = false;
    edition.hidden = true;
  };
  let minuterie;
  zone.oninput = () => {
    ajuster();
    dire("…");
    clearTimeout(minuterie);
    minuterie = setTimeout(enregistrer, 700);
  };
  const ouvrir = () => {
    if (!edition.hidden) return;
    zone.value = bloc.texte;
    rendu.hidden = true;
    edition.hidden = false;
    ajuster();
    zone.focus({ preventScroll: true });
  };
  zone.onblur = () => {
    clearTimeout(minuterie);
    // Tant que ce n'est pas enregistré, le texte tapé reste à l'écran.
    if (zone.value.trim() !== bloc.texte || refuses.has(bloc.id)) return enregistrer();
    fermer();
    if (!attente.size) dire("Enregistré");
  };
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
  annuler.onclick = () => {
    zone.value = bloc.avant;
    enregistrer();
  };
  afficher(bloc.html);
  return el("div", { className: "bloc" }, rendu, edition, modifie);
}
