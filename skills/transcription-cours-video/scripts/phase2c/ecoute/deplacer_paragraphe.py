"""Un paragraphe qui change de diapo : le prendre au bord d'un bloc, le poser au bord de l'autre, et savoir quels
blocs il lie."""

from texte_de_travail.decouper_en_paragraphes import PUCE, paragraphes


def detacher(texte, premier):
    """(texte restant, premier ou dernier paragraphe). Rien d'autre ne se déplace : l'ordre du cours est gardé."""
    parties = paragraphes(texte)
    if not parties:
        raise ValueError("Aucun paragraphe à déplacer.")
    _, passage = parties.pop(0 if premier else -1)
    return "".join(s + p for s, p in parties).strip(), passage


def coller(haut, bas):
    """Deux textes l'un sous l'autre. Deux puces qui se suivent restent une seule liste."""
    if not haut or not bas:
        return haut or bas
    meme_liste = PUCE.match(bas) and PUCE.match(paragraphes(haut)[-1][1])
    return haut + ("\n" if meme_liste else "\n\n") + bas


def suivre(deplacements, de, vers, passage):
    """La liste des déplacements, avec celui-ci. Un passage déplacé deux fois n'y est qu'une fois."""
    suite = [dict(d) for d in deplacements]
    deja = next((d for d in suite if d["vers"] == de and d["passage"] == passage), None)
    if deja:
        deja["vers"] = vers
    else:
        suite.append({"de": de, "vers": vers, "passage": passage})
    return [d for d in suite if d["de"] != d["vers"]]


def lies(etat, bloc):
    """Les autres blocs modifiés qui ont échangé un passage avec celui-ci, de proche en proche."""
    vus, a_voir = {bloc}, [bloc]
    while a_voir:
        b = a_voir.pop()
        voisins = {x for d in etat["deplacements"] for x in (d["de"], d["vers"]) if b in (d["de"], d["vers"])} - vus
        vus |= voisins
        a_voir += voisins
    return sorted(x for x in vus - {bloc} if x in etat["blocs"])
