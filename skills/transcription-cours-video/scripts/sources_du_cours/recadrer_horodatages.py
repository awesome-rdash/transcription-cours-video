"""Recaler les horodatages et les segments sur un extrait de la vidéo."""


def recadrer(diapos, debut=0, duree=None):
    """Horodatages d'un extrait : la diapo déjà affichée au début est gardée, à 0."""
    diapos = sorted(diapos, key=lambda d: d["t"])
    avant = [d for d in diapos if d["t"] <= debut]
    dedans = avant[-1:] + [d for d in diapos if d["t"] > debut and (duree is None or d["t"] < debut + duree)]
    return [{**d, "t": round(max(d["t"] - debut, 0), 2)} for d in dedans]


def recadrer_segments(segments, debut=0, duree=None):
    """Un cours monté a une vidéo décalée par rapport à l'audio. Chaque segment dit
    [début dans le cours, début dans la vidéo, fin dans le cours].
    Rend (début et durée à prendre dans la vidéo, segments de l'extrait)."""
    limite = float("inf") if duree is None else debut + duree
    gardes = [[max(c, debut), v + max(debut - c, 0), min(f, limite)] for c, v, f in segments]
    gardes = [x for x in gardes if x[2] > x[0]]
    if not gardes:
        return None
    if not debut and duree is None:
        return 0, None, gardes
    v0 = max(min(v for _, v, _ in gardes) - 1, 0)
    v1 = max(v + f - c for c, v, f in gardes)
    return v0, v1 - v0, [[c - debut, v - v0, f - debut] for c, v, f in gardes]
