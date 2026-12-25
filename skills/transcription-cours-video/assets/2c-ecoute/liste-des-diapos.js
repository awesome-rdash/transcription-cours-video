// Liste des diapos

import { $ } from "./elements-de-page.js";

export function fermerListe() {
  document.body.classList.remove("liste-ouverte");
  $("menu").setAttribute("aria-expanded", "false");
}
$("menu").onclick = () => $("menu").setAttribute("aria-expanded", String(document.body.classList.toggle("liste-ouverte")));
$("cours").addEventListener("click", fermerListe);
