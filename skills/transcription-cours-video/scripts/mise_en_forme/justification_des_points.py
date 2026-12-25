"""Sur quoi repose une correction, un doute ou un écart : sa justification, puis ce que dit chaque source."""


def citer(source):
    titre = f"[{source['titre']}]({source['lien']})" if source.get("lien") else source["titre"]
    page = f", {source['page']}" if source.get("page") else ""
    # Un cours d'avant « apport » le dit dans la justification.
    apport = f" : {source['apport'].rstrip('. ')}" if source.get("apport") else ""
    return titre + page + apport


def justifier(correction):
    sources = " ; ".join(map(citer, correction.get("sources") or []))
    return " ".join(x for x in (correction.get("justification"), sources and f"Source : {sources}.") if x)
