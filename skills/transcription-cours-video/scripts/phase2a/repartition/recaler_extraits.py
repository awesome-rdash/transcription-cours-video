"""Recaler les passages et les diapos d'un extrait sur la ligne de temps du cours recomposé."""

from sources_du_cours.recadrer_horodatages import recadrer
from texte_de_travail.passages_par_diapo import decouper


def garder(segments, debut, fin):
    """Un passage à cheval sur une coupure va du côté de son milieu : ni perdu, ni en double."""
    return [s for s in segments if debut <= (s["debut"] + s["fin"]) / 2 < fin]


def recaler_segments(segments, debut, fin, place):
    def recaler(t):
        return round(min(max(t, debut), fin) - debut + place, 2)

    return [
        {
            **s,
            "debut": recaler(s["debut"]),
            "fin": recaler(s["fin"]),
            **({"mots": [recaler(t) for t in s["mots"]]} if s.get("mots") else {}),
        }
        for s in garder(segments, debut, fin)
    ]


def recaler_diapos(diapos, segments, debut, fin, place):
    """Sans numéro : ils se donnent une fois tous les extraits réunis."""
    gardees = recadrer([{**d, "t": d["debut"]} for d in diapos], debut, fin - debut)
    # Affichée avant la coupure et rien n'est dit dessus : c'est la dernière diapo de l'autre cours.
    if len(gardees) > 1 and gardees[0]["debut"] < debut and not garder(segments, debut, debut + gardees[1]["t"]):
        gardees = [{**gardees[1], "t": 0}, *gardees[2:]]
    return [
        {"debut": round(d["t"] + place, 1), "titre": d.get("titre"), "texte": d.get("texte"), "image": d.get("image")}
        for d in gardees
    ]


def parties_sans_diapo(segments, place):
    """Un extrait sans diapo, à côté d'extraits qui en ont : des parties de dix minutes."""
    depuis_zero = [{**s, "debut": s["debut"] - place, "fin": s["fin"] - place} for s in segments]
    return [
        {"debut": round(d["debut"] + place, 1), "titre": d["titre"], "texte": None, "image": None}
        for d, _ in decouper(depuis_zero, [])
    ]
