// Texte d'une diapo : ses paragraphes, enregistrés ensemble

import { annuler, diaposLiees, fleche } from "./deplacement.js";
import { el } from "./dom.js";
import { attente, dire, envoyer, refuses } from "./enregistrement.js";
import { creerParagraphe } from "./paragraphe.js";

const NEUF = { separateur: "\n\n", texte: "", html: "" };

export function creerBloc(bloc, diapo) {
  let lignes = [];
  let verrou = false;
  let minuterie;
  const corps = el("div");
  const ajouter = el("button", { type: "button", className: "ajouter" }, "+ Ajouter un paragraphe");
  const retablir = el("button", { type: "button" });
  const modifie = el("div", { className: "modifie" }, "Modifié", retablir);
  bloc.cadre = el("div", { className: "bloc" }, corps, ajouter, modifie);

  const texte = () =>
    lignes.reduce((t, l) => (l.valeur() ? t + (t && l.separateur) + l.valeur() : t), "").trim();
  const enregistrer = () =>
    envoyer(bloc.id, { bloc: bloc.id, texte: texte() }, (recu) => {
      Object.assign(bloc, recu.blocs[0]);
      refermer();
    });
  const suivi = {
    ouvrir: () => {
      if (!verrou) bloc.cadre.classList.add("ouvert");
      return !verrou;
    },
    taper: () => {
      dire("…");
      clearTimeout(minuterie);
      minuterie = setTimeout(enregistrer, 700);
    },
    quitter: () => {
      clearTimeout(minuterie);
      if (texte() !== bloc.texte || refuses.has(bloc.id)) enregistrer();
      refermer();
    },
  };
  const montrer = () => {
    const fin = bloc.paragraphes.length - 1;
    lignes = bloc.paragraphes.map((p, i) => {
      const fleches = [i ? null : fleche(bloc, diapo, -1, p.texte), i < fin ? null : fleche(bloc, diapo, 1, p.texte)];
      return creerParagraphe(p, fleches.filter(Boolean), suivi);
    });
    const vide = el("p", { className: "vide" }, "Rien n'est écrit pour cette diapo.");
    corps.replaceChildren(...(lignes.length ? lignes.map((l) => l.ligne) : [vide]));
    bloc.cadre.classList.remove("ouvert");
    modifie.hidden = bloc.texte === bloc.avant;
    const ensemble = bloc.lies.length ? ` (diapos ${diaposLiees(bloc)} ensemble)` : "";
    retablir.textContent = `Revenir au texte d'avant${ensemble}`;
  };
  // Les paragraphes ouverts se referment ensemble, une fois quittés et enregistrés : un texte refusé reste à l'écran.
  // Le délai laisse finir le clic qui a fait quitter : la page ne bouge pas sous la souris.
  const refermer = () =>
    setTimeout(() => {
      const occupe = lignes.some((l) => l.actif()) || refuses.has(bloc.id) || attente.has(bloc.id);
      if (occupe || !lignes.some((l) => l.ouvert())) return;
      montrer();
      if (!attente.size) dire(refuses.values().next().value || "Enregistré", refuses.size > 0);
    }, 200);

  ajouter.onclick = () => {
    if (verrou) return;
    const neuf = creerParagraphe(NEUF, [], suivi);
    if (!lignes.length) corps.replaceChildren();
    lignes.push(neuf);
    corps.append(neuf.ligne);
    neuf.ouvrir();
  };
  retablir.onclick = () => {
    clearTimeout(minuterie);
    annuler(bloc);
  };
  bloc.verrouiller = (oui) => {
    verrou = oui;
    for (const b of bloc.cadre.querySelectorAll("button")) b.disabled = oui;
  };
  // Le serveur a changé ce texte : déplacement ou retour en arrière.
  bloc.remplacer = (vue) => {
    Object.assign(bloc, vue);
    bloc.verrouiller(false);
    montrer();
  };
  montrer();
  return bloc.cadre;
}
