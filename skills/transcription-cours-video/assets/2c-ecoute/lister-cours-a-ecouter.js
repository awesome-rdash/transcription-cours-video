// Accueil des écoutes, servi par 2c-ecouter-cours.py accueil : la liste des cours, rangée par ce qui reste à faire

import { $, el } from "./elements-de-page.js";

const GROUPES = [
  ["en_cours", "En cours", "Un clic, et tu reprends où tu t'étais arrêté."],
  ["a_reprendre", "Finis, à reprendre par Claude", "Dis à Claude : « reprends les cours écoutés »."],
  ["a_ecouter", "À écouter", ""],
  ["fait", "Déjà repris par Claude", ""],
];

const pluriel = (n, mot) => `${n} ${mot}${n > 1 ? "s" : ""}`;

function avancement(c) {
  const morceaux = [];
  if (c.ecoutees) morceaux.push(`${pluriel(c.ecoutees, "diapo")} sur ${c.diapos}`);
  if (c.points) morceaux.push(c.reponses ? `${pluriel(c.reponses, "réponse")} sur ${c.points}` : `${pluriel(c.points, "point")} à trancher`);
  if (c.position) morceaux.push(`arrêté à ${c.position}`);
  return morceaux.join(" · ");
}

function ligne(c) {
  const numero = c.numero ? `${c.type} ${c.numero}. ` : "";
  const lien = el("a", { href: `cours/${c.id}/` }, numero + c.titre);
  const points = c.points ? el("a", { href: `points/${c.id}/`, className: "points" }, "Points seulement") : null;
  return el("li", {}, lien, el("small", {}, avancement(c)), points);
}

const ue = (c) => [c.semestre && `S${c.semestre}`, c.ue_numero && `UE ${c.ue_numero}`, c.ue_nom].filter(Boolean).join(" · ") || "Autres";

function groupe([statut, titre, aide], cours) {
  const choisis = cours.filter((c) => c.statut === statut);
  if (!choisis.length) return [];
  const parUe = Map.groupBy ? Map.groupBy(choisis, ue) : new Map([["", choisis]]);
  const listes = [...parUe].flatMap(([nom, siens]) => [el("h3", {}, nom), el("ul", {}, ...siens.map(ligne))]);
  const replie = statut === "fait";
  return [
    el("details", { open: !replie }, el("summary", {}, el("h2", {}, `${titre} (${choisis.length})`)), aide ? el("p", {}, aide) : null, ...listes),
  ];
}

const simple = (texte) => texte.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();

async function charger() {
  const reponse = await fetch("liste");
  const cours = await reponse.json();
  const montrer = () => {
    const mots = simple($("filtre").value).split(/\s+/);
    const gardes = cours.filter((c) => mots.every((m) => simple(`${ue(c)} ${c.type} ${c.numero} ${c.titre}`).includes(m)));
    $("cours").replaceChildren(...GROUPES.flatMap((g) => groupe(g, gardes)));
    $("message").textContent = gardes.length || !cours.length ? "" : "Aucun cours ne correspond.";
  };
  $("filtre").hidden = !cours.length;
  $("filtre").oninput = montrer;
  montrer();
  if (!cours.length) $("message").textContent = "Aucun cours prêt : il faut un cours rédigé, relu par Opus, et son audio.";
}

const recharger = () => charger().catch(() => ($("message").textContent = "Liste impossible à charger : relance le raccourci « Écoute des cours »."));
recharger();
// Retour depuis un cours : l'avancement a changé.
addEventListener("pageshow", (e) => e.persisted && recharger());
