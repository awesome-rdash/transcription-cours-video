// Enregistrement : une file, la dernière valeur de chaque champ gagne, nouvel essai en cas de coupure

import { $ } from "./elements-de-page.js";
import { ROUVRIR } from "./etat-partage-de-page.js";

export const attente = new Map();
export const refuses = new Map(); // un refus reste affiché tant qu'il n'est pas corrigé
let envoiEnCours = false;

export function dire(message, probleme = false) {
  $("etat").textContent = message;
  $("etat").classList.toggle("probleme", probleme);
}

export function envoyer(cle, contenu, apres = null, siRefuse = null) {
  attente.delete(cle);
  attente.set(cle, { contenu, apres, siRefuse });
  return vider();
}

async function vider() {
  if (envoiEnCours) return;
  envoiEnCours = true;
  while (attente.size) {
    const [cle, envoi] = attente.entries().next().value;
    let reponse;
    try {
      reponse = await fetch("enregistrer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(envoi.contenu),
      });
    } catch {
      dire(`Non enregistré : ${ROUVRIR}`, true);
      setTimeout(vider, 3000);
      break;
    }
    if (attente.get(cle) === envoi) attente.delete(cle);
    const recu = await reponse.json().catch(() => ({}));
    if (reponse.ok) refuses.delete(cle);
    else refuses.set(cle, recu.erreur || "Enregistrement refusé.");
    if (reponse.ok) envoi.apres?.(recu);
    else envoi.siRefuse?.();
    dire(refuses.values().next().value || "Enregistré", refuses.size > 0);
  }
  envoiEnCours = false;
}

addEventListener("beforeunload", (e) => {
  document.activeElement?.blur();
  if (attente.size || refuses.size) e.preventDefault();
});
