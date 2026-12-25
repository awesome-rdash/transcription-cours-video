// Lecteur

import { $, el } from "./elements-de-page.js";
import { dire } from "./enregistrer-corrections.js";
import { etat } from "./etat-partage-de-page.js";
import { hms } from "./afficher-durees.js";

export const audio = $("audio");

function jouer() {
  audio.play().catch(() => dire("Lecture impossible ici : demande à Claude d'ouvrir ton navigateur habituel", true));
}

export function ecouter(t) {
  audio.currentTime = t;
  jouer();
}

function basculer() {
  if (!audio.paused) return audio.pause();
  audio.currentTime = Math.max(audio.currentTime - 1.5, 0); // pour retrouver le début de la phrase
  jouer();
}

const sauter = (s) => (audio.currentTime = Math.max(0, Math.min(audio.currentTime + s, audio.duration || Infinity)));

export function boutonEcouter(t) {
  const b = el("button", { type: "button", className: "ecouter", title: "Écouter à cet endroit" }, hms(t));
  b.onclick = () => ecouter(t);
  return b;
}

audio.onerror = () => dire("Audio illisible ici : demande à Claude d'ouvrir ton navigateur habituel", true);
if (audio.error) audio.onerror(); // la page se charge en plusieurs fichiers : l'erreur a pu arriver avant

$("lire").onclick = basculer;
$("reculer").onclick = () => sauter(-10);
$("avancer").onclick = () => sauter(10);
$("passer").onclick = () => ecouter(etat.blancs.find((x) => x.debut <= audio.currentTime && audio.currentTime < x.fin).fin);
$("position").oninput = (e) => (audio.currentTime = Number(e.target.value));
$("vitesse").onchange = (e) => (audio.playbackRate = Number(e.target.value));

addEventListener("keydown", (e) => {
  if (e.ctrlKey && e.code === "Space") basculer();
  else if (e.altKey && e.key === "ArrowUp") sauter(-10);
  else if (e.altKey && e.key === "ArrowDown") sauter(10);
  else return;
  e.preventDefault();
});
