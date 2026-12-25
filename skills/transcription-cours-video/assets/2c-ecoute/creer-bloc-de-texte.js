// Texte d'une diapo : ses paragraphes, enregistrés ensemble

import { annuler, diaposLiees, fleche } from "./deplacer-paragraphe.js";
import { el } from "./elements-de-page.js";
import { attente, dire, envoyer, refuses } from "./enregistrer-corrections.js";
import { creerParagraphe } from "./corriger-paragraphe.js";

const NEUF = { separateur: "\n\n", texte: "", html: "" };
document.execCommand("defaultParagraphSeparator", false, "p");

function outil(nom, titre, action) {
  const b = el("button", { type: "button", title: titre }, nom);
  b.onmousedown = (e) => e.preventDefault(); // garde la sélection
  b.onclick = action;
  return b;
}

export function creerBloc(bloc, diapo) {
  let lignes = [];
  let verrou = false;
  let minuterie;
  let champ; // celui du paragraphe où l'on écrit
  const corps = el("div", { className: "paragraphes" });
  const ajouter = el("button", { type: "button", className: "ajouter" }, "+ Ajouter un paragraphe");
  const retablir = el("button", { type: "button" });
  const valider = outil("Terminé", "Fermer le paragraphe (Échap)", () => champ.zone.blur());
  valider.className = "principal";
  const miseEnForme = el(
    "div",
    { className: "mise-en-forme" },
    outil("Gras", "Mettre la sélection en gras (Ctrl + B)", () => champ.gras()),
    outil("🗣 Oral", "Ce qui suit n'est dit qu'à l'oral", () => champ.oral()),
    outil("Inaudible", "Passage impossible à comprendre", () => champ.inaudible()),
    valider,
  );
  const modifie = el("div", { className: "modifie" }, "Modifié", retablir);
  bloc.cadre = el("div", { className: "bloc" }, corps, el("div", { className: "outils" }, ajouter, miseEnForme), modifie);

  const texte = () =>
    lignes.reduce((t, l) => (l.valeur() ? t + (t && l.separateur) + l.valeur() : t), "").trim();
  const enregistrer = () =>
    envoyer(bloc.id, { bloc: bloc.id, texte: texte() }, (recu) => {
      Object.assign(bloc, recu.blocs[0]);
      refermer();
    });
  const suivi = {
    ouvrir: (nouveau) => {
      if (verrou) return false;
      champ = nouveau;
      bloc.cadre.classList.add("ouvert");
      return true;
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
      const l = creerParagraphe(p, fleches.filter(Boolean), suivi);
      l.ligne.classList.toggle("puce", /^([-*]|\d+\.) /.test(p.texte));
      return l;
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
