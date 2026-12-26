"""Les intitulés d'un cours, tels qu'ils s'affichent : séance, unité d'enseignement, période."""


def seance(infos):
    """« CM 5 »."""
    return _reunir(" ", infos.get("type"), infos.get("numero"))


def unite(infos):
    """« UE 2.8 · Processus obstructifs »."""
    return _reunir(" · ", _numeroter("UE", infos.get("ue_numero")), infos.get("ue_nom"))


def periode(infos):
    """« Semestre 3 / 2025-2026 »."""
    return _reunir(" / ", _numeroter("Semestre", infos.get("semestre")), infos.get("annee_universitaire"))


def _numeroter(mot, numero):
    return f"{mot} {numero}" if numero else ""


def _reunir(separateur, *morceaux):
    return separateur.join(str(m) for m in morceaux if m)
