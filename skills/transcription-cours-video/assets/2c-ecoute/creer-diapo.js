// Une diapo

import { cocher } from "./afficher-avancement.js";
import { creerBloc } from "./creer-bloc-de-texte.js";
import { $, el } from "./elements-de-page.js";
import { etat } from "./etat-partage-de-page.js";
import { boutonEcouter, ecouter } from "./lecteur-audio.js";
import { fermerListe } from "./liste-des-diapos.js";
import { creerNote } from "./note-pour-claude.js";
import { creerPoint } from "./trancher-point.js";
import { hms } from "./afficher-durees.js";

let partie = ""; // dernier grand titre affiché : deux lots de suite peuvent porter le même

export function creerDiapo(d, i) {
  // La vidéo commence souvent bien avant la parole.
  d.ecoute = i || !d.segments.length ? d.debut : Math.max(d.debut, d.segments[0][0] - 5);
  d.entendu = new Set();
  d.coche = el("input", { type: "checkbox" });
  d.coche.onchange = () => cocher(d, d.coche.checked);
  const suivante = el("button", { type: "button" }, "Écoutée, suivante");
  suivante.onclick = () => {
    cocher(d, true);
    etat.diapos[i + 1]?.carte.scrollIntoView({ block: "start" });
  };
  d.passages = d.segments.map(([debut, fin, texte]) => {
    const bouton = el("button", { type: "button", title: hms(debut) }, texte);
    bouton.onclick = () => ecouter(debut);
    return { debut, fin, bouton };
  });
  const brut = el(
    "details",
    { className: "brut" },
    el("summary", {}, "Transcription brute"),
    el("p", {}, ...d.passages.flatMap((p) => [p.bouton, " "])),
  );
  let image = null;
  if (d.image) {
    image = el("button", { type: "button", className: "vignette", title: "Agrandir" });
    image.append(el("img", { src: d.image, alt: d.titre }));
    image.onclick = () => {
      $("loupe").querySelector("img").src = d.image;
      $("loupe").showModal();
    };
  }
  d.carte = el(
    "article",
    { id: "d" + d.n },
    el("div", { className: "ligne" }, el("h3", {}, el("span", {}, d.n + ". "), d.titre), boutonEcouter(d.ecoute)),
    el(
      "div",
      { className: image ? "corps" : "corps seul" },
      image,
      el("div", {}, ...d.blocs.map((b) => creerBloc(b, d)), ...d.points.map((p) => creerPoint(p, d)), creerNote(d)),
    ),
    d.passages.length ? brut : null,
    el("div", { className: "bas", hidden: etat.seulsDoutes }, el("label", {}, d.coche, " Écoutée"), i + 1 < etat.diapos.length ? suivante : null),
  );
  d.lien = el(
    "a",
    { href: "#d" + d.n },
    el("span", {}, String(d.n)),
    el("span", {}, d.titre),
    el("span", { className: "signes" }),
  );
  d.carte.hidden = d.lien.hidden = etat.seulsDoutes && !d.points.length;
  const nouvelles = etat.seulsDoutes ? [] : d.parties.filter((t) => t !== partie && (partie = t));
  const titres = nouvelles.map((t, j) => el("h2", { className: "partie", id: `p${d.n}-${j}` }, t));
  d.liens = [...titres.map((h) => el("a", { href: "#" + h.id, className: "titre" }, h.textContent)), d.lien];
  for (const lien of d.liens) lien.onclick = fermerListe;
  return [...titres, d.carte];
}

$("loupe").onclick = () => $("loupe").close();
