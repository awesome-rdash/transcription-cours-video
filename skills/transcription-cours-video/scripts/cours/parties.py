"""Les parties d'un cours : les passages de la transcription rangés sous chaque diapo."""

from socle.temps import hms

SANS_DIAPO = 600  # secondes par partie quand la vidéo n'a pas de diapo


def decouper(segments, diapos):
    """Range chaque passage sous la diapo affichée au milieu du passage."""
    if not diapos:
        fin = segments[-1]["fin"] if segments else 0
        diapos = [
            {"n": i + 1, "debut": i * SANS_DIAPO, "titre": f"Partie {i + 1}", "image": None}
            for i in range(int(fin // SANS_DIAPO) + 1)
        ]
    parties, k = [(d, []) for d in diapos], 0
    for s in segments:
        milieu = (s["debut"] + s["fin"]) / 2
        while k + 1 < len(diapos) and diapos[k + 1]["debut"] <= milieu:
            k += 1
        parties[k][1].append(s)
    return parties


def diapo_au_moment(diapos, t):
    """La diapo affichée à cet instant ; avant la première, c'est elle."""
    return next((d for d in reversed(diapos) if d["debut"] <= t), diapos[0])


def compter_mots(segments):
    return sum(len(s["texte"].split()) for s in segments)


def titre_diapo(d):
    return f"{d['n']}. {d.get('titre') or 'Diapo sans titre'} ({hms(d['debut'])})"
