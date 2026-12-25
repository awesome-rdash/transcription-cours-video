// Départ

import { marquer } from "./afficher-avancement.js";
import { montrerBlancs } from "./montrer-blancs.js";
import { creerDiapo } from "./creer-diapo.js";
import { $ } from "./elements-de-page.js";
import { dire } from "./enregistrer-corrections.js";
import { depuisAccueil, etat } from "./etat-partage-de-page.js";
import { audio } from "./lecteur-audio.js";
import { montrerReperes } from "./reperes-sur-la-barre.js";
import { suivre } from "./suivre-audio.js";
import { hms } from "./afficher-durees.js";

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
