"""Les personnes d'un cours : intervenants et auteurs du support, chacune avec son nom et son statut."""

import re

AVANT_LE_NOM = {"Dr", "Dre", "Pr", "Pre"}


def personnes(valeur):
    """[{"nom", "statut"}]. Les anciens cours ont un texte, « Dr Anne Martin » : le statut en est séparé."""
    gens = []
    for p in valeur if isinstance(valeur, list) else [valeur]:
        if isinstance(p, str):
            titre, nom = re.fullmatch(r"(?:(Dre?|Pre?)\.? )?(.*)", p.strip(), re.DOTALL).groups()
            p = {"nom": nom, "statut": titre}
        if p and p["nom"]:
            gens.append({"nom": p["nom"], **({"statut": p["statut"]} if p.get("statut") else {})})
    return gens


def intervenants(infos):
    return personnes(infos.get("intervenants") or infos.get("intervenant"))


def auteurs_support(infos):
    return personnes(infos.get("auteurs_support"))


def noms(gens):
    """« Dr Paul Durand, Léa Petit (IDE) »."""

    def nommer(nom, statut=None):
        if not statut:
            return nom
        return f"{statut} {nom}" if statut in AVANT_LE_NOM else f"{nom} ({statut})"

    return ", ".join(nommer(**p) for p in gens)


def etiquette(singulier, pluriel, gens):
    return pluriel if len(gens) > 1 else singulier
