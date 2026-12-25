"""Les lignes de NN.corrections.jsonl : corrections, doutes, écarts et leurs décisions."""

TYPES = {"correction": "Corrections", "doute": "Incertitudes", "ecart": "Écarts avec la ressource"}


def justifier(correction):
    """Justification, suivie des sources consultées."""

    def citer(s):
        titre = f"[{s['titre']}]({s['lien']})" if s.get("lien") else s["titre"]
        return titre + (f", {s['page']}" if s.get("page") else "")

    sources = " ; ".join(map(citer, correction.get("sources") or []))
    return " ".join(x for x in (correction.get("justification"), sources and f"Source : {sources}.") if x)


def a_lever(c):
    """Doutes et écarts sans décision, dans l'ordre du cours : leur numéro sert à y répondre."""
    return [x for x in c.corrections() if x["type"] in ("doute", "ecart") and not x.get("decision")]


def maintenus(corrections):
    """Points présentés à la personne mais restés incertains : le PDF les signale par une icône."""
    return [x for x in corrections if str(x.get("decision") or "").lower().startswith("doute maintenu")]


def tranches_avec_source(corrections):
    """Points tranchés, hors doutes maintenus, pour lesquels une source a été citée."""
    gardes = maintenus(corrections)
    return [x for x in corrections if x.get("decision") and x.get("sources") and x not in gardes]


def ecarts_de_source(corrections):
    """Ceux dont la source change un fait : le texte les signale par un encadré Écart."""
    return [x for x in tranches_avec_source(corrections) if x.get("ecart_source")]


def sources_citees(corrections):
    """{titre: lien}, chaque source une seule fois, même citée pour plusieurs points ou plusieurs pages."""
    uniques = {}
    for s in (s for c in corrections for s in c.get("sources") or []):
        uniques[s["titre"]] = uniques.get(s["titre"]) or s.get("lien")
    return uniques


def sources_a_comparer(corrections):
    """Ceux où personne n'a dit si la source change un fait."""
    return [x for x in tranches_avec_source(corrections) if x.get("ecart_source") is None]
