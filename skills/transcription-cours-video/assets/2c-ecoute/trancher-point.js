// Doute ou écart à trancher

import { marquer } from "./afficher-avancement.js";
import { el } from "./elements-de-page.js";
import { envoyer } from "./enregistrer-corrections.js";
import { boutonEcouter, ecouter } from "./lecteur-audio.js";

const CHOIX = {
  doute: (x) => [`confirmé à l'écoute : « ${x.origine} »`, "impossible à savoir à l'écoute"],
  ecart: () => ["garder l'oral, confirmé à l'écoute", "suivre la diapo", "impossible à savoir à l'écoute"],
};
const COURT = {
  doute: ["C'est bien ce qui est dit", "Impossible à savoir"],
  ecart: ["Garder l'oral", "Suivre la diapo", "Impossible à savoir"],
};

// Les adresses écrites dans un texte deviennent des liens.
const lier = (url, nom) => el("a", { href: url, target: "_blank", rel: "noreferrer" }, nom);
const avecLiens = (texte) =>
  texte.split(/(https?:\/\/[^\s<>«»"]*[^\s<>«»".,;:)\]])/).map((x, i) => (i % 2 ? lier(x, x) : x));

const ICONES = [[/^relecture/i, "🎧"], [/^(ressource|document)/i, "📄"], [/^coll[eè]ge|^référentiel/i, "📘"],
  [/^diapo/i, "🖼️"], [/coll[eè]ge|référentiel/i, "📘"], [/diapo/i, "🖼️"]];

// Une ligne par élément. Une justification d'un seul bloc est coupée aux phrases, sauf la relecture citée.
function raisons(justification) {
  let lignes = justification.split("\n");
  if (lignes.length === 1) {
    const [avant, ...relecture] = justification.split(/(?=Relecture automatique)/);
    lignes = [...avant.split(/(?<=\.)\s+(?=[A-ZÀ-Ü])/), ...relecture];
  }
  return lignes.filter((x) => x.trim()).map((ligne) => {
    const icone = ICONES.find(([motif]) => motif.test(ligne.trim()))?.[1] || "•";
    return el("li", {}, el("span", { ariaHidden: "true" }, icone), el("span", {}, ...avecLiens(ligne.trim())));
  });
}

export function creerPoint(point, diapo) {
  const champ = el("input", { type: "text", value: point.reponse, placeholder: "Ou écris ce que tu entends" });
  champ.setAttribute("aria-label", "Ta réponse");
  const carte = el("div", { className: "point" });
  const boutons = CHOIX[point.type](point).map((reponse, i) => {
    const b = el("button", { type: "button" }, COURT[point.type][i]);
    b.onclick = () => {
      champ.value = champ.value === reponse ? "" : reponse;
      repondre();
    };
    b.reponse = reponse;
    return b;
  });
  const montrer = () => {
    point.reponse = champ.value.trim();
    carte.classList.toggle("repondu", Boolean(point.reponse));
    for (const b of boutons) b.setAttribute("aria-pressed", String(b.reponse === point.reponse));
  };
  const repondre = () => {
    montrer();
    marquer(diapo);
    envoyer(point.id, { point: point.id, reponse: point.reponse });
  };
  champ.onchange = repondre;
  const ecoute = boutonEcouter(point.t);
  ecoute.onclick = () => ecouter(Math.max(point.t - 3, 0));
  const nature = point.type === "doute" ? "Doute" : "Écart avec la diapo ou un document";
  const sources = point.sources.map((s) => {
    const page = s.page ? `, ${s.page}` : "";
    // Ce que dit la source, la valeur en gras.
    const apport = s.apport ? [" : ", ...s.apport.split("**").map((m, i) => (i % 2 ? el("b", {}, m) : m))] : [];
    const nom = /^https?:\/\//.test(s.lien || "") ? [lier(s.lien, s.titre)] : avecLiens(s.titre);
    return el("li", {}, el("span", { ariaHidden: "true" }, "📚"), el("span", {}, ...nom, page, ...apport));
  });
  carte.append(
    el("p", { className: "nature" }, nature, ecoute),
    el("p", {}, "👂 Je crois avoir entendu : « ", el("b", {}, point.origine), " »"),
    ...(point.justification
      ? [el("p", { className: "titre" }, "Pourquoi ça coince"), el("ul", {}, ...raisons(point.justification))]
      : []),
    ...(point.recommandation
      ? [el("p", { className: "recommandation" }, "💡 ", el("b", {}, "Recommandation : "), ...avecLiens(point.recommandation))]
      : []),
    ...(sources.length ? [el("p", { className: "titre" }, "Sources"), el("ul", { className: "sources" }, ...sources)] : []),
    el("div", { className: "choix" }, ...boutons),
    champ,
  );
  montrer();
  return carte;
}
