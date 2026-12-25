// Un paragraphe dit sous une diapo mais qui parle de la voisine : le déplacer, et annuler des deux côtés

import { el } from "./elements-de-page.js";
import { dire, envoyer, refuses } from "./enregistrer-corrections.js";
import { etat } from "./etat-partage-de-page.js";

const recevoir = (recu) => {
  for (const vue of recu.blocs) {
    etat.diapos.flatMap((d) => d.blocs).find((b) => b.id === vue.id)?.remplacer(vue);
  }
};

function deplacer(bloc, passage, voisine, cible, classe) {
  if (refuses.has(cible.id)) return dire(`Corrige d'abord le texte de la diapo ${voisine.n}.`, true);
  // Rien ne change des deux côtés avant la réponse : le paragraphe qui arrive serait effacé.
  const verrouiller = (oui) => [bloc, cible].forEach((b) => b.verrouiller(oui));
  verrouiller(true);
  const apres = (recu) => {
    recevoir(recu);
    voisine.carte.hidden = false; // page des doutes : la voisine peut être cachée
    bloc.cadre.querySelector("." + classe)?.focus({ preventScroll: true }); // le paragraphe suivant a repris le bouton
  };
  envoyer(bloc.id, { deplacer: bloc.id, vers: cible.id, passage }, apres, () => verrouiller(false));
}

// Le premier paragraphe d'une diapo (pas de -1) peut finir celle d'avant ; le dernier (1), commencer celle d'après.
export function fleche(bloc, diapo, pas, passage) {
  const bord = (d, i) => d?.blocs.at(i < 0 ? 0 : -1);
  const voisine = etat.diapos[etat.diapos.indexOf(diapo) + pas];
  const cible = bord(voisine, -pas);
  if (!cible || bloc !== bord(diapo, pas)) return null;
  const classe = pas < 0 ? "monter" : "descendre";
  const titre = `Envoyer ce paragraphe ${pas < 0 ? "à la fin" : "au début"} de la diapo ${voisine.n}`;
  const b = el("button", { type: "button", className: classe, title: titre }, `${pas < 0 ? "↑" : "↓"} Diapo ${voisine.n}`);
  b.setAttribute("aria-label", titre);
  b.onclick = () => deplacer(bloc, passage, voisine, cible, classe);
  return b;
}

export const annuler = (bloc) => envoyer(bloc.id, { annuler: bloc.id }, recevoir);

// « 3, 4 et 5 »
export function diaposLiees(bloc) {
  const liees = etat.diapos.filter((d) => d.blocs.some((b) => b === bloc || bloc.lies.includes(b.id)));
  return new Intl.ListFormat("fr").format(liees.map((d) => String(d.n)));
}
