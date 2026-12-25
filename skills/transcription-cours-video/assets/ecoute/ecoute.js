// Page d'écoute, servie par 6-ecouter-et-corriger.py. Les textes affichés viennent du serveur, qui les met en forme.

import { demarrer } from "./depart.js";
import { dire } from "./enregistrement.js";
import { ROUVRIR } from "./etat.js";
import "./fin.js";

demarrer().catch(() => dire(`Page impossible à charger : ${ROUVRIR}`, true));
