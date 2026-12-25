"""Les marques du texte rédigé : {{diapo N}}, [⚠ à vérifier, <heure>] et les encadrés Doute et Écart."""

import re

from cours.parties import titre_diapo

MARQUE = re.compile(r"\{\{diapo (\d+)\}\}")
DOUTE = re.compile(r"\[⚠ à vérifier, ([\d:]+)\]")
ENCADRE_DOUTE = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Doute\*\*", re.M)
ENCADRE_ECART = re.compile(r"^(?:🗣\ufe0f?\s*)?\*\*Écart\*\*.*(?:\n.*\S.*)*", re.M)  # tout le paragraphe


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
