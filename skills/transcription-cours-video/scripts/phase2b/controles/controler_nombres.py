"""Contrôle des nombres : inventés ou perdus."""

import re

from mise_en_forme.justification_des_points import justifier
from texte_de_travail.corrections_jsonl import ecarts_de_source, maintenus
from texte_de_travail.marques_du_texte import DOUTE, ENCADRE_ECART, MARQUE

DE_ZERO_A_SEIZE = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize"
NOMBRES = {mot: str(n) for n, mot in enumerate(DE_ZERO_A_SEIZE.split())}
NOMBRES |= {
    "une": "1",
    "vingt": "20",
    "trente": "30",
    "quarante": "40",
    "cinquante": "50",
    "soixante": "60",
    "cent": "100",
    "mille": "1000",
}


def nombres(texte):
    """Nombres d'un texte, écrits en chiffres ou en lettres."""
    texte = re.sub(r"(?<=\d)[   ](?=\d{3}\b)", "", texte.lower())
    chiffres = {n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", texte)}
    return chiffres | {NOMBRES[m] for m in re.findall(r"[a-zé]+", texte) if m in NOMBRES}


def controler_nombres(texte, source, corrections, diapos):
    """Un nombre absent de la source a pu être inventé ; un nombre non repris, perdu."""
    problemes = []
    source = re.sub(r"^(## .*|image : .*|support : .*|# Lot .*)$|^\[[\d:]+\]", "", source, flags=re.M)
    justifies = nombres(
        " ".join(str(x.get(k) or "") for x in corrections for k in ("origine", "correction", "decision"))
    )
    titres = nombres(" ".join(d.get("titre") or "" for d in diapos))
    sans_marques = DOUTE.sub("", MARQUE.sub("", texte))
    # Un encadré Écart, et lui seul, peut reprendre les nombres de la source citée.
    cites = nombres(" ".join(map(justifier, ecarts_de_source(corrections) + maintenus(corrections))))
    ecarts = nombres(" ".join(ENCADRE_ECART.findall(sans_marques))) - cites
    if ajoutes := (nombres(ENCADRE_ECART.sub("", sans_marques)) | ecarts) - nombres(source) - justifies - titres:
        problemes.append(f"nombres absents de la source : {sorted(ajoutes)}")
    en_chiffres = nombres(re.sub(r"[a-zé]+", " ", source.lower()))
    if perdus := en_chiffres - nombres(texte) - justifies:
        problemes.append(f"nombres de la source non repris : {sorted(perdus)}")
    return problemes
