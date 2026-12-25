// Le champ où l'on corrige un paragraphe : dans sa mise en forme, ou en texte brut quand la conversion en perdrait

import { el } from "./elements-de-page.js";
import { enMarkdown } from "./html-en-markdown.js";

const BLOC = /^(DIV|[UO]L|LI|P)$/;

// Les retours à la ligne entre deux balises se verraient dans un champ : seuls ceux du texte restent.
function nettoyer(rendu) {
  const marche = document.createTreeWalker(rendu, NodeFilter.SHOW_TEXT);
  const textes = [];
  while (marche.nextNode()) textes.push(marche.currentNode);
  for (const n of textes) {
    if (!BLOC.test(n.parentNode.nodeName)) continue;
    if (!n.previousSibling || BLOC.test(n.previousSibling.nodeName)) n.data = n.data.replace(/^\n/, "");
    if (!n.nextSibling || BLOC.test(n.nextSibling.nodeName)) n.data = n.data.replace(/\n$/, "");
    if (!n.data) n.remove();
  }
}

function surPlace(rendu) {
  Object.assign(rendu, { contentEditable: "true", spellcheck: true, lang: "fr" });
  rendu.setAttribute("role", "textbox");
  rendu.setAttribute("aria-multiline", "true");
  rendu.addEventListener("paste", (e) => {
    e.preventDefault(); // le texte seul, sans la mise en forme d'où il vient
    document.execCommand("insertText", false, e.clipboardData.getData("text/plain").replaceAll("\r", ""));
  });
  rendu.addEventListener("keydown", (e) => {
    if (e.key !== "Enter" || !e.shiftKey) return;
    e.preventDefault(); // un simple retour à la ligne disparaîtrait à l'affichage
    document.execCommand("insertParagraph");
  });
  return {
    zone: rendu,
    lire: () => enMarkdown(rendu),
    gras: () => document.execCommand("bold"),
    oral: () => {
      if (document.queryCommandState("bold")) document.execCommand("bold"); // la marque n'est jamais en gras
      document.execCommand("insertText", false, "🗣 ");
    },
    inaudible: () => document.execCommand("insertHTML", false, "<em>(inaudible)</em> "),
  };
}

function brut(rendu, texte) {
  const zone = el("textarea", { spellcheck: true, lang: "fr", value: texte, hidden: true });
  const ajuster = () => {
    zone.style.height = "auto";
    zone.style.height = zone.scrollHeight + 4 + "px";
  };
  const inserer = (avant, apres = "") => {
    const choisi = zone.value.slice(zone.selectionStart, zone.selectionEnd);
    zone.setRangeText(avant + choisi + apres, zone.selectionStart, zone.selectionEnd, "end");
    if (!choisi && apres) zone.selectionEnd = zone.selectionStart -= apres.length;
    zone.dispatchEvent(new Event("input"));
  };
  zone.addEventListener("input", ajuster);
  rendu.tabIndex = 0;
  rendu.onfocus = () => {
    rendu.hidden = true;
    zone.hidden = false;
    ajuster();
    zone.focus({ preventScroll: true });
  };
  return {
    zone,
    lire: () => zone.value.trimEnd(),
    gras: () => inserer("**", "**"),
    oral: () => inserer("🗣 "),
    inaudible: () => inserer("*(inaudible)*"),
  };
}

export function creerChamp(rendu, texte) {
  nettoyer(rendu);
  return enMarkdown(rendu) === texte ? surPlace(rendu) : brut(rendu, texte);
}
