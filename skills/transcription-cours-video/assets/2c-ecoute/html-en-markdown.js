// Le texte modifié dans sa mise en forme redevient du Markdown, celui des fichiers du cours

const SIGNES = { STRONG: "**", B: "**", EM: "*", I: "*" };

// « **mot **» ne serait pas du gras : les espaces sortent des signes.
function entourer(signe, texte) {
  const [, avant, coeur, apres] = texte.match(/^(\s*)([\s\S]*?)(\s*)$/);
  return coeur ? avant + signe + coeur + signe + apres : texte;
}

function enLigne(n, dans = "") {
  const nom = n.nodeName.toUpperCase();
  if (nom === "#TEXT") return n.data;
  if (nom === "BR") return "\n";
  if (nom === "SVG") return ""; // l'icône d'un encadré vient de son mot en gras
  const signe = SIGNES[nom];
  const texte = [...n.childNodes].map((x) => enLigne(x, dans + (signe || "") + " ")).join("");
  if (nom === "BUTTON") return `[${texte}]`; // ⚠ à vérifier
  if (nom === "A") return `[${texte}](${n.getAttribute("href")})`;
  return signe && !dans.split(" ").includes(signe) ? entourer(signe, texte) : texte;
}

const decaler = (texte) => texte.replace(/^/gm, "    ");

function liste(n) {
  let numero = 0;
  const lignes = [...n.childNodes].map((x) => {
    if (/^[UO]L$/.test(x.nodeName)) return decaler(liste(x)); // sous-liste posée par le navigateur
    const [premier, ...suite] = x.nodeName === "LI" ? blocs(x) : [];
    if (!premier) return "";
    return [(n.nodeName === "OL" ? `${++numero}. ` : "- ") + premier, ...suite.map(decaler)].join("\n");
  });
  return lignes.filter(Boolean).join("\n");
}

function blocs(n) {
  const trouves = [];
  let courant = "";
  const vider = () => {
    // Deux gras qui se touchent n'en font qu'un.
    if (courant.trim()) trouves.push(courant.replaceAll("****", "").trim());
    courant = "";
  };
  for (const x of n.childNodes) {
    if (/^([UO]L|P|DIV|LI)$/.test(x.nodeName)) {
      vider();
      trouves.push(...(/^[UO]L$/.test(x.nodeName) ? [liste(x)] : blocs(x)));
    } else courant += enLigne(x);
  }
  vider();
  return trouves.filter(Boolean);
}

export const enMarkdown = (n) => blocs(n).join("\n\n");
