"""La durée du cours : de la première à la dernière parole, sans les blancs de l'enregistrement."""

BLANC = 30  # secondes sans parole qui séparent deux prises de parole
ESSAI = 100  # mots ; en dessous, avant ou après le cours : essai de micro, mot isolé, phrase inventée sur un silence


def duree_du_cours(c):
    """En secondes. Les pauses au milieu comptent. Avant la transcription : la durée de l'enregistrement."""
    if not c.segments:
        return c.infos.get("duree")
    prises = []
    for s in c.segments:
        if not prises or s["debut"] - prises[-1]["fin"] >= BLANC:
            prises.append({"debut": s["debut"], "fin": s["fin"], "mots": 0})
        prises[-1]["fin"] = max(prises[-1]["fin"], s["fin"])
        prises[-1]["mots"] += len(s["texte"].split())
    longues = [p for p in prises if p["mots"] >= ESSAI] or prises
    return round(longues[-1]["fin"] - longues[0]["debut"])
