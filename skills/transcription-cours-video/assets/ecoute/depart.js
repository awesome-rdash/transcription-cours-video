// Départ

import { marquer } from "./avancement.js";
import { montrerBlancs } from "./blancs.js";
import { creerDiapo } from "./diapo.js";
import { $ } from "./dom.js";
import { dire } from "./enregistrement.js";
import { depuisAccueil, etat } from "./etat.js";
import { audio } from "./lecteur.js";
import { montrerReperes } from "./reperes.js";
import { suivre } from "./suivi.js";
import { hms } from "./temps.js";

export async function demarrer() {
  const reponse = await fetch("donnees");
  const recu = await reponse.json();
  etat.diapos = recu.diapos;
  etat.seulsDoutes = recu.doutes;
  document.body.classList.toggle("doutes", etat.seulsDoutes);
  $("tous").hidden = !depuisAccueil;
  if (etat.seulsDoutes) $("suivre").checked = $("auto").checked = false;
  document.title = (etat.seulsDoutes ? "Doutes : " : "Écoute : ") + recu.titre;
  $("titre").textContent = recu.titre;
  $("cours").append(...etat.diapos.flatMap(creerDiapo));
  $("diapos").append(...etat.diapos.flatMap((d) => d.liens));
  etat.diapos.forEach(marquer);
  const caler = () => {
    $("duree").textContent = hms(audio.duration);
    $("position").max = Math.floor(audio.duration);
    montrerBlancs();
    montrerReperes();
    const points = etat.diapos.flatMap((d) => d.points);
    const premier = etat.seulsDoutes && (points.find((p) => !p.reponse) || points[0]);
    audio.currentTime = premier ? Math.max(premier.t - 3, 0) : recu.position || etat.diapos[0].ecoute;
    suivre();
    if (recu.position && !etat.seulsDoutes) etat.active.carte?.scrollIntoView({ block: "start" });
  };
  if (audio.readyState) caler();
  else audio.onloadedmetadata = caler;
  dire("Enregistré");
}
