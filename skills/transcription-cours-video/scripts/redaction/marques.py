"""Les marques du texte rédigé : {{diapo N}} et [⚠ à vérifier, <heure>]."""

import re

from cours.parties import titre_diapo

MARQUE = re.compile(r"\{\{diapo (\d+)\}\}")
DOUTE = re.compile(r"\[⚠ à vérifier, ([\d:]+)\]")


def remplacer_marques(texte, diapos):
    """{{diapo N}} devient le titre de la diapo et son image."""
    par_n = {d["n"]: d for d in diapos}

    def bloc(m):
        d = par_n.get(int(m[1]))
        if d is None:
            raise ValueError(f"diapo {m[1]} inconnue")
        alt = re.sub(r"[\[\]]", "", d.get("titre") or f"Diapo {d['n']}")
        return f"### {titre_diapo(d)}" + (f"\n\n![{alt}]({d['image']})" if d.get("image") else "")

    return MARQUE.sub(bloc, texte)
