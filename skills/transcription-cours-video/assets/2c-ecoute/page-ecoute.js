// Page d'écoute, servie par 2c-ecouter-cours.py. Les textes affichés viennent du serveur, qui les met en forme.

import { demarrer } from "./demarrer-page.js";
import { dire } from "./enregistrer-corrections.js";
import { ROUVRIR } from "./etat-partage-de-page.js";
import "./finir-ecoute.js";

demarrer().catch(() => dire(`Page impossible à charger : ${ROUVRIR}`, true));
