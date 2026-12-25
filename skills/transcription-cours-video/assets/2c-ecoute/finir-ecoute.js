// Fin : bilan et « J'ai fini »

import { $, el } from "./elements-de-page.js";
import { attente, envoyer } from "./enregistrer-corrections.js";
import { depuisAccueil, etat } from "./etat-partage-de-page.js";
import { audio } from "./lecteur-audio.js";

$("finir").onclick = () => {
  const ecoutees = etat.diapos.filter((d) => d.ecoutee).length;
  const points = etat.diapos.flatMap((d) => d.points);
  const ouverts = points.filter((p) => !p.reponse).length;
  const reste = ouverts ? ` Il reste ${ouverts} point${ouverts > 1 ? "s" : ""} sans réponse.` : "";
  const partielle = ecoutees < etat.diapos.length ? " La relecture sera indiquée comme partielle." : "";
  const aucune = " Sans diapo cochée, les fichiers indiqueront « Pas de relecture humaine ».";
  $("resume").textContent = `${ecoutees} diapo${ecoutees > 1 ? "s" : ""} écoutée${ecoutees > 1 ? "s" : ""} sur ${etat.diapos.length}.`;
  $("resume").textContent += (ecoutees ? partielle : aucune) + reste;
  if (etat.seulsDoutes) $("resume").textContent = `Points avec une réponse : ${points.length - ouverts} sur ${points.length}.`;
  $("bilan").showModal();
};
$("continuer").onclick = () => $("bilan").close();
$("confirmer").onclick = () => {
  audio.pause();
  $("bilan").close();
  envoyer("fini", { fini: true }, () => {
    attente.clear();
    const fin = el("div", { className: "fin" });
    const suite = depuisAccueil
      ? ["Quand tu veux, dis à Claude : « reprends les cours écoutés ». ", el("a", { href: "../../" }, "Tous les cours")]
      : ["Tu peux fermer cette page. Claude reprend la suite."];
    fin.append(el("h2", {}, "C'est enregistré"), el("p", {}, ...suite));
    document.body.replaceChildren(fin);
  });
};
