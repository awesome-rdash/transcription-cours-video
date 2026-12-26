"""Horodatages et dates, tels qu'ils s'affichent."""

from datetime import datetime

MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def hms(secondes, separateur=":"):
    """35:10, ou 1:02:03 après une heure. Avec un autre séparateur : 00-35-10."""
    s = int(secondes)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    if separateur != ":":
        return separateur.join(f"{x:02d}" for x in (h, m, s))
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def duree_fr(secondes):
    """1 h 13, ou 45 min : à la minute près."""
    h, m = divmod(round(secondes / 60), 60)
    return f"{h} h {m:02d}" if h else f"{m} min"


def date_fr(valeur):
    """2026-12-22 ou 2026-12-22T23:40+01:00 ; tout autre texte est rendu tel quel."""
    try:
        d = datetime.fromisoformat(valeur)
    except (TypeError, ValueError):
        return valeur
    jour = f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"
    return jour if len(valeur) == 10 else f"{jour} à {d.hour} h {d.minute:02d}"
