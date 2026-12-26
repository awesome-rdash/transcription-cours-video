// Ce que le CSS ne sait pas faire : placer le texte autour d'une image, faire tenir une partie sur une page.
// Mesuré à la largeur de la page imprimée.
addEventListener("load", () => {
  const body = document.body;
  body.style.width = "178mm";
  const mm = body.getBoundingClientRect().width / 178;

  // Bloc qui laisserait un blanc sous l'image : encadré ou puce plus long qu'elle, paragraphe qui commence à son pied.
  const creuse = (bloc, bas) => {
    const { top, bottom } = bloc.getBoundingClientRect();
    if (bloc.matches("p:not(.encadre)")) return top > bas - 5 * mm && top < bas + 7 * mm;
    return top < bas + 7 * mm && bottom > bas + 3 * mm;
  };

  for (const image of document.querySelectorAll(".contenu img.a-cote")) {
    const { height, bottom } = image.getBoundingClientRect();
    const titre = image.parentElement.previousElementSibling;
    // Le titre réserve la place de l'image : sinon il reste en bas de page et l'image passe à la suivante.
    if (titre?.matches("h2, h3")) titre.style.setProperty("--image", `${height / mm + 8}mm`);

    const blocs = [];
    let suivant = image.parentElement.nextElementSibling;
    for (; suivant && !suivant.matches("h2, h3"); suivant = suivant.nextElementSibling) {
      blocs.push(...(suivant.matches("ul, ol") ? suivant.children : [suivant]));
    }
    // Il commence à gauche, sous l'image. Les suivants aussi, puisqu'ils viennent après lui.
    const premier = blocs.find((bloc) => creuse(bloc, bottom));
    if (premier) premier.style.clear = "left";
  }

  // Fiche technique, sommaire et notice : une page chacune (297 mm moins les marges), quitte à les réduire.
  for (const partie of document.querySelectorAll(".fiche, .sommaire, .notice")) {
    for (let z = 1; z > 0.6 && partie.getBoundingClientRect().height > 261 * mm; z -= 0.02) partie.style.zoom = z;
  }
  // Page de garde : seul son plan se réduit, pour ne pas couvrir la mention du bas.
  const plan = document.querySelector(".garde .plan ol");
  const limite = document.querySelector(".garde .origine").getBoundingClientRect().top;
  const bas = () => plan.lastElementChild.getBoundingClientRect().bottom;
  for (let z = 1; plan && z > 0.4 && bas() > limite; z -= 0.02) plan.style.zoom = z;
  body.style.width = "";
});
