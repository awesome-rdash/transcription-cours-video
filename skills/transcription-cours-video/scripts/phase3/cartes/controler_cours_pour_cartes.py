"""Ce qui rendrait « Cours pour les cartes » trompeur : un repère illisible, un texte perdu, une marque oubliée."""

import re

from phase3.cartes.noter_points_non_tranches import MARQUE
from phase3.diapos_exportees.choisir_diapos_exportees import points_ouverts

REPERE = re.compile(r"## (?:p\. (\d+)|Page inconnue) — \S")


def controler(contenu, pivot, pages):
    """Rend la liste des défauts. Relit le fichier depuis les données, sans passer par ce qui l'a composé."""
    lignes, defauts = contenu.partition("\n\n")[2].splitlines(), []  # l'en-tête explique les marques
    for ligne in lignes:
        if ligne.startswith("## "):
            repere = REPERE.match(ligne)
            if not repere:
                defauts.append(f"repère illisible : {ligne}")
            elif repere[1] and not 1 <= int(repere[1]) <= pages:
                defauts.append(f"page absente du support, qui en a {pages} : {ligne}")
        if ligne.startswith("==="):
            defauts.append(f"ligne prise pour un repère : {ligne}")
        if "⚠" in ligne or re.match(r"\s*!\[", ligne):
            defauts.append(f"marque ou image restée : {ligne[:80]}")
    return defauts + manques(lignes, pivot)


def manques(lignes, pivot):
    presentes, defauts = {" ".join(x.split()) for x in lignes}, []
    titrees = {int(n) for x in lignes for n in re.findall(r"^### (?:Diapo|Partie) (\d+) \(", x)}
    for d in pivot["diapos"]:
        if (d["texte"] or points_ouverts(d)) and d["n"] not in titrees:
            defauts.append(f"diapo {d['n']} absente")
        texte = re.sub(r"[ \t]*\[⚠[^]]*\]", "", re.sub(r"^## .*", "", d["texte"], flags=re.M))
        perdues = [x for x in texte.splitlines() if x.strip() and " ".join(x.split()) not in presentes]
        defauts += [f"texte perdu, diapo {d['n']} : {x[:80]}" for x in perdues]
    ouverts = sum(len(points_ouverts(d)) for d in pivot["diapos"])
    if (notes := sum(x.startswith(MARQUE) for x in lignes)) != ouverts:
        defauts.append(f"{notes} point(s) non tranché(s) sur {ouverts}")
    return defauts
