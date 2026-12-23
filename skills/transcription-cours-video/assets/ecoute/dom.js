// Retrouver et fabriquer des éléments de la page

export const $ = (id) => document.getElementById(id);

export function el(nom, proprietes = {}, ...enfants) {
  const e = Object.assign(document.createElement(nom), proprietes);
  e.append(...enfants.filter((x) => x !== null));
  return e;
}
