// État de la page que plusieurs modules lisent ou changent

// Page ouverte depuis la liste des cours (page-accueil.html), qui vit sans Claude, et non par « ouvrir ».
export const depuisAccueil = location.pathname !== "/";
export const ROUVRIR = depuisAccueil ? "relance le raccourci « Écoute des cours »" : "demande à Claude de rouvrir la page";

export const etat = {
  diapos: [],
  active: null, // diapo qu'on entend
  blancs: [], // moments où rien n'est transcrit
  seulsDoutes: false, // ouvrir --doutes : seulement les diapos qui ont un point à trancher
};
