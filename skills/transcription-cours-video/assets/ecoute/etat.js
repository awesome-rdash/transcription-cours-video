// État de la page que plusieurs modules lisent ou changent

export const etat = {
  diapos: [],
  active: null, // diapo qu'on entend
  blancs: [], // moments où rien n'est transcrit
  seulsDoutes: false, // ouvrir --doutes : seulement les diapos qui ont un point à trancher
};
