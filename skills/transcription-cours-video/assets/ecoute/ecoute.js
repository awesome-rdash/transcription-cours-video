"use strict";
// Page d'écoute, servie par 6-ecouter-et-corriger.py. Les textes affichés viennent du serveur, qui les met en forme.

const $ = (id) => document.getElementById(id);
const audio = $("audio");
let diapos = [];
let active = null; // diapo qu'on entend
let passage = null; // passage de la transcription qu'on entend
let blancs = []; // moments où rien n'est transcrit
const BLANC = 10; // secondes
let seulsDoutes = false; // ouvrir --doutes : seulement les diapos qui ont un point à trancher
let partie = ""; // dernier grand titre affiché : deux lots de suite peuvent porter le même

// Petits outils

function el(nom, proprietes = {}, ...enfants) {
  const e = Object.assign(document.createElement(nom), proprietes);
  e.append(...enfants.filter((x) => x !== null));
  return e;
}

function hms(secondes) {
  const s = Math.floor(secondes || 0);
  const deux = (x) => String(x).padStart(2, "0");
  const minutes = deux(Math.floor((s % 3600) / 60));
  return (s >= 3600 ? Math.floor(s / 3600) + ":" : "") + minutes + ":" + deux(s % 60);
}

const enSecondes = (heure) => heure.split(":").reduce((s, x) => s * 60 + Number(x), 0);

function boutonEcouter(t) {
  const b = el("button", { type: "button", className: "ecouter", title: "Écouter à cet endroit" }, hms(t));
  b.onclick = () => ecouter(t);
  return b;
}

// Enregistrement : une file, la dernière valeur de chaque champ gagne, nouvel essai en cas de coupure

const attente = new Map();
const refuses = new Map(); // un refus reste affiché tant qu'il n'est pas corrigé
let envoiEnCours = false;

function dire(message, probleme = false) {
  $("etat").textContent = message;
  $("etat").classList.toggle("probleme", probleme);
}

function envoyer(cle, contenu, apres = null) {
  attente.delete(cle);
  attente.set(cle, { contenu, apres });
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
      dire("Non enregistré : demande à Claude de rouvrir la page", true);
      setTimeout(vider, 3000);
      break;
    }
    if (attente.get(cle) === envoi) attente.delete(cle);
    const recu = await reponse.json().catch(() => ({}));
    if (reponse.ok) refuses.delete(cle);
    else refuses.set(cle, recu.erreur || "Enregistrement refusé.");
    if (reponse.ok && envoi.apres) envoi.apres(recu);
    dire(refuses.values().next().value || "Enregistré", refuses.size > 0);
  }
  envoiEnCours = false;
}

addEventListener("beforeunload", (e) => {
  document.activeElement?.blur();
  if (attente.size || refuses.size) e.preventDefault();
});

// Lecteur

function jouer() {
  audio.play().catch(() => dire("Lecture impossible ici : demande à Claude d'ouvrir ton navigateur habituel", true));
}

function ecouter(t) {
  audio.currentTime = t;
  jouer();
}

function basculer() {
  if (!audio.paused) return audio.pause();
  audio.currentTime = Math.max(audio.currentTime - 1.5, 0); // pour retrouver le début de la phrase
  jouer();
}

const sauter = (s) => (audio.currentTime = Math.max(0, Math.min(audio.currentTime + s, audio.duration || Infinity)));

const enEdition = () => document.activeElement?.matches("textarea, .point input");

// Secondes vraiment entendues : sauter une diapo ne doit pas la marquer écoutée.
let precedent = 0;

function noterEntendu(t) {
  const lu = t - precedent;
  if (active?.entendu && !audio.paused && lu > 0 && lu < 5) {
    for (let s = Math.floor(precedent); s <= t; s++) active.entendu.add(s);
  }
  precedent = t;
}

function quitter(d) {
  if (!$("auto").checked || !d?.entendu || d.ecoutee) return;
  const parole = d.segments.flatMap(([debut, fin]) => {
    const premiere = Math.ceil(debut);
    return Array.from({ length: Math.max(Math.floor(fin) - premiere, 0) }, (_, i) => premiere + i);
  });
  const entendues = parole.filter((s) => d.entendu.has(s)).length;
  if (d.entendu.size && entendues >= 0.8 * parole.length) cocher(d, true);
}

// Points à trancher : un repère sur la barre, annoncé 5 s d'avance (secondes réelles, quelle que soit la vitesse).
let reperes = []; // points, dans l'ordre de l'audio

function montrerReperes() {
  reperes = diapos.flatMap((d) => d.points).sort((a, b) => a.t - b.t);
  for (const p of reperes) {
    const nom = `${p.type === "doute" ? "Doute" : "Écart"} à ${hms(p.t)}`;
    p.repere = el("button", { type: "button", title: nom, className: p.reponse ? "repondu" : "" });
    p.repere.setAttribute("aria-label", nom);
    p.repere.style.left = (100 * p.t) / audio.duration + "%";
    p.repere.onclick = () => ecouter(Math.max(p.t - 6, 0));
    $("doutes").append(p.repere);
  }
}

function compter() {
  const t = audio.currentTime;
  const vitesse = audio.playbackRate;
  const p = reperes.find((x) => !x.reponse && x.t - t <= 5 * vitesse && t - x.t < 3);
  $("rebours").hidden = !p;
  if (!p) return;
  $("rebours").textContent = t < p.t ? Math.ceil((p.t - t) / vitesse) : p.type === "doute" ? "Doute" : "Écart";
  $("rebours").style.left = `calc(8px + (100% - 16px) * ${p.t / audio.duration})`;
}

function suivre() {
  const t = audio.currentTime;
  noterEntendu(t);
  compter();
  $("heure").textContent = hms(t);
  $("position").value = t;
  const blanc = blancs.find((x) => x.debut <= t && t < x.fin);
  $("passer").hidden = !blanc || blanc.fin >= audio.duration;
  $("passer").textContent = blanc ? `Blanc : aller à ${hms(blanc.fin)}` : "";
  // Avant et après le cours, c'est le blanc qui est montré dans la liste, pas une diapo.
  const d = blanc?.lien ? blanc : diapos.findLast((x) => x.debut <= t) || diapos[0];
  if (d && d !== active) {
    for (const e of document.querySelectorAll("nav .actif, article.actif")) e.classList.remove("actif");
    quitter(active);
    active = d;
    d.carte?.classList.add("actif");
    d.lien.classList.add("actif");
    if (!audio.paused && $("suivre").checked && !enEdition()) d.carte?.scrollIntoView({ block: "start" });
    // scrollIntoView déplacerait aussi la page : la liste défile seule.
    if (!d.lien.hidden) $("diapos").scrollTop = d.lien.offsetTop - $("diapos").clientHeight / 3;
  }
  const p = d?.passages?.findLast((x) => x.debut <= t && t < x.fin + 1) || null;
  if (p !== passage) {
    passage?.bouton.classList.remove("actif");
    p?.bouton.classList.add("actif");
    passage = p;
  }
}

audio.ontimeupdate = suivre;
audio.onseeked = suivre;
audio.onended = () => quitter(active);
audio.onplay = audio.onpause = () => {
  document.body.classList.toggle("lit", !audio.paused);
  $("lire").setAttribute("aria-label", audio.paused ? "Lecture" : "Pause");
  if (audio.paused) noterPosition();
};
audio.onerror = () => dire("Audio illisible ici : demande à Claude d'ouvrir ton navigateur habituel", true);

// Aller d'un doute à l'autre ne doit pas déplacer le repère d'une écoute complète.
const noterPosition = () => seulsDoutes || envoyer("position", { position: audio.currentTime });
setInterval(() => audio.paused || noterPosition(), 15000);

$("lire").onclick = basculer;
$("reculer").onclick = () => sauter(-10);
$("avancer").onclick = () => sauter(10);
$("passer").onclick = () => ecouter(blancs.find((x) => x.debut <= audio.currentTime && audio.currentTime < x.fin).fin);
$("position").oninput = (e) => (audio.currentTime = Number(e.target.value));
$("vitesse").onchange = (e) => (audio.playbackRate = Number(e.target.value));

addEventListener("keydown", (e) => {
  if (e.ctrlKey && e.code === "Space") basculer();
  else if (e.altKey && e.key === "ArrowUp") sauter(-10);
  else if (e.altKey && e.key === "ArrowDown") sauter(10);
  else return;
  e.preventDefault();
});

// Blancs : avant le cours, après, et les longues pauses

function trouverBlancs() {
  const trouves = [];
  let fin = 0;
  for (const [debut, finPassage] of diapos.flatMap((d) => d.segments)) {
    // On reprend un peu avant la parole, comme pour la première diapo.
    if (debut - fin >= BLANC) trouves.push({ debut: fin, fin: fin ? debut - 1 : diapos[0].ecoute });
    fin = Math.max(fin, finPassage);
  }
  if (fin && audio.duration - fin >= BLANC) trouves.push({ debut: fin, fin: audio.duration });
  return trouves;
}

function montrerBlancs() {
  blancs = trouverBlancs();
  for (const b of blancs) {
    const texte = `Blanc de ${hms(b.debut)} à ${hms(b.fin)}`;
    const zone = el("button", { type: "button", title: texte + " : rien de transcrit" });
    zone.setAttribute("aria-label", texte);
    zone.style.left = (100 * b.debut) / audio.duration + "%";
    zone.style.width = (100 * (b.fin - b.debut)) / audio.duration + "%";
    zone.onclick = () => ecouter(b.debut);
    $("blancs").append(zone);
    const avant = b.debut === 0;
    if (seulsDoutes || (!avant && b.fin < audio.duration)) continue;
    b.lien = el("a", { href: "#", className: "blanc", title: "Rien de transcrit. Cliquer pour écouter." });
    b.lien.append(`${avant ? "Avant" : "Après"} le cours : ${texte.toLowerCase()}`);
    b.lien.onclick = (e) => {
      e.preventDefault();
      fermerListe();
      ecouter(b.debut);
    };
    $("diapos")[avant ? "prepend" : "append"](b.lien);
  }
}

// Texte d'une diapo

function creerBloc(bloc) {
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

// Doute ou écart à trancher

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

function creerPoint(point, diapo) {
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
    const nom = /^https?:\/\//.test(s.lien || "") ? [lier(s.lien, s.titre)] : avecLiens(s.titre);
    return el("li", {}, el("span", { ariaHidden: "true" }, "📚"), el("span", {}, ...nom, page));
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

// Une diapo

const faite = (d) => (seulsDoutes ? d.points.every((p) => p.reponse) : d.ecoutee);

function marquer(d) {
  const ouverts = d.points.filter((p) => !p.reponse).length;
  const signes = d.lien.querySelector(".signes");
  signes.replaceChildren(
    ouverts ? el("span", { className: "ouvert", title: `${ouverts} point(s) à trancher` }, "⚠\ufe0e ") : "",
    faite(d) ? el("span", { className: "fait", title: seulsDoutes ? "Tout est répondu" : "Écoutée" }, "✓") : "",
  );
  d.coche.checked = d.ecoutee;
  for (const p of d.points) p.repere?.classList.toggle("repondu", Boolean(p.reponse));
  compter();
  for (const e of [d.lien, d.carte]) {
    e.classList.remove("vert", "orange", "rouge");
    e.classList.add(faite(d) ? "vert" : ouverts ? "rouge" : "orange");
  }
  const aFaire = diapos.filter((x) => !x.lien.hidden);
  $("barre").style.width = (100 * aFaire.filter(faite).length) / aFaire.length + "%";
}

function cocher(d, ecoutee) {
  d.ecoutee = ecoutee;
  if (!ecoutee) d.entendu.clear(); // décochée : il faudra la réécouter pour la cocher seule
  marquer(d);
  envoyer("diapo" + d.n, { diapo: d.n, ecoutee });
}

function creerDiapo(d, i) {
  // La vidéo commence souvent bien avant la parole.
  d.ecoute = i || !d.segments.length ? d.debut : Math.max(d.debut, d.segments[0][0] - 5);
  d.entendu = new Set();
  d.coche = el("input", { type: "checkbox" });
  d.coche.onchange = () => cocher(d, d.coche.checked);
  const suivante = el("button", { type: "button" }, "Écoutée, suivante");
  suivante.onclick = () => {
    cocher(d, true);
    diapos[i + 1]?.carte.scrollIntoView({ block: "start" });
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
      el("div", {}, ...d.blocs.map(creerBloc), ...d.points.map((p) => creerPoint(p, d))),
    ),
    d.passages.length ? brut : null,
    el("div", { className: "bas", hidden: seulsDoutes }, el("label", {}, d.coche, " Écoutée"), i + 1 < diapos.length ? suivante : null),
  );
  d.lien = el(
    "a",
    { href: "#d" + d.n },
    el("span", {}, String(d.n)),
    el("span", {}, d.titre),
    el("span", { className: "signes" }),
  );
  d.carte.hidden = d.lien.hidden = seulsDoutes && !d.points.length;
  const nouvelles = seulsDoutes ? [] : d.parties.filter((t) => t !== partie && (partie = t));
  const titres = nouvelles.map((t, j) => el("h2", { className: "partie", id: `p${d.n}-${j}` }, t));
  d.liens = [...titres.map((h) => el("a", { href: "#" + h.id, className: "titre" }, h.textContent)), d.lien];
  for (const lien of d.liens) lien.onclick = fermerListe;
  return [...titres, d.carte];
}

// Liste, loupe, fin

function fermerListe() {
  document.body.classList.remove("liste-ouverte");
  $("menu").setAttribute("aria-expanded", "false");
}
$("menu").onclick = () => $("menu").setAttribute("aria-expanded", String(document.body.classList.toggle("liste-ouverte")));
$("cours").addEventListener("click", fermerListe);
$("loupe").onclick = () => $("loupe").close();

$("finir").onclick = () => {
  const ecoutees = diapos.filter((d) => d.ecoutee).length;
  const points = diapos.flatMap((d) => d.points);
  const ouverts = points.filter((p) => !p.reponse).length;
  const reste = ouverts ? ` Il reste ${ouverts} point${ouverts > 1 ? "s" : ""} sans réponse.` : "";
  const partielle = ecoutees < diapos.length ? " La relecture sera indiquée comme partielle." : "";
  const aucune = " Sans diapo cochée, les fichiers indiqueront « Pas de relecture humaine ».";
  $("resume").textContent = `${ecoutees} diapo${ecoutees > 1 ? "s" : ""} écoutée${ecoutees > 1 ? "s" : ""} sur ${diapos.length}.`;
  $("resume").textContent += (ecoutees ? partielle : aucune) + reste;
  if (seulsDoutes) $("resume").textContent = `Points avec une réponse : ${points.length - ouverts} sur ${points.length}.`;
  $("bilan").showModal();
};
$("continuer").onclick = () => $("bilan").close();
$("confirmer").onclick = () => {
  audio.pause();
  $("bilan").close();
  envoyer("fini", { fini: true }, () => {
    attente.clear();
    const fin = el("div", { className: "fin" });
    fin.append(el("h2", {}, "C'est enregistré"), el("p", {}, "Tu peux fermer cette page. Claude reprend la suite."));
    document.body.replaceChildren(fin);
  });
};

// Départ

async function demarrer() {
  const reponse = await fetch("donnees");
  const recu = await reponse.json();
  diapos = recu.diapos;
  seulsDoutes = recu.doutes;
  document.body.classList.toggle("doutes", seulsDoutes);
  if (seulsDoutes) $("suivre").checked = $("auto").checked = false;
  document.title = (seulsDoutes ? "Doutes : " : "Écoute : ") + recu.titre;
  $("titre").textContent = recu.titre;
  $("cours").append(...diapos.flatMap(creerDiapo));
  $("diapos").append(...diapos.flatMap((d) => d.liens));
  diapos.forEach(marquer);
  const caler = () => {
    $("duree").textContent = hms(audio.duration);
    $("position").max = Math.floor(audio.duration);
    montrerBlancs();
    montrerReperes();
    const points = diapos.flatMap((d) => d.points);
    const premier = seulsDoutes && (points.find((p) => !p.reponse) || points[0]);
    audio.currentTime = premier ? Math.max(premier.t - 3, 0) : recu.position || diapos[0].ecoute;
    suivre();
    if (recu.position && !seulsDoutes) active.carte?.scrollIntoView({ block: "start" });
  };
  if (audio.readyState) caler();
  else audio.onloadedmetadata = caler;
  dire("Enregistré");
}
demarrer().catch(() => dire("Page impossible à charger : demande à Claude de la rouvrir", true));
