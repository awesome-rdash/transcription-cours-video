// Un onglet et une étape visibles à la fois. L'adresse les retient : #doutes, #etape-3.
const onglets = [...document.querySelectorAll('main > section')];
const fiches = [...document.querySelectorAll('.fiche')];

function choisir(elements, id) {
  for (const e of elements) {
    e.hidden = e.id !== id;
    const lien = document.querySelector(`a[href="#${e.id.replace('voir-', '')}"]`);
    if (e.hidden) lien.removeAttribute('aria-current');
    else lien.setAttribute('aria-current', 'true');
  }
}

function montrer() {
  const id = 'voir-' + location.hash.slice(1);
  const fiche = fiches.find((f) => f.id === id);
  const onglet = fiche ? onglets[0] : onglets.find((o) => o.id === id) || onglets[0];
  const change = onglet.hidden;
  choisir(onglets, onglet.id);
  choisir(fiches, (fiche || fiches.find((f) => !f.hidden)).id);
  // Un nouvel onglet se lit depuis son début, sans remonter jusqu'au titre de la page.
  const haut = document.querySelector('main').offsetTop - document.querySelector('nav').offsetHeight;
  if (change && scrollY > haut) scrollTo(0, haut);
  if (fiche) {
    fiche.scrollTop = 0;
    // Sur petit écran, la fiche précédente se referme au-dessus et décale la liste.
    fiche.previousElementSibling.scrollIntoView({ block: 'nearest' });
  }
}

addEventListener('hashchange', montrer);
montrer();
