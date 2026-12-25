"""Les personnes d'un cours : intervenants et auteurs du support, chacune avec son nom et son statut."""

AVANT_LE_NOM = {"Dr", "Dre", "Pr", "Pre"}


def personnes(gens):
    """[{"nom", "statut"}], sans les noms ni les statuts vides."""
    return [{k: p[k] for k in ("nom", "statut") if p.get(k)} for p in gens or [] if p.get("nom")]


def intervenants(infos):
    return personnes(infos.get("intervenants"))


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
