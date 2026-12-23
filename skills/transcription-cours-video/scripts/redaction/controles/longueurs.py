"""Contrôle des longueurs : paragraphes et puces à aérer."""

import re


def en_blocs(texte):
    """Paragraphes et puces."""
    return re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.) )", texte)


def controler_longueurs(texte, limite=60):
    """Paragraphes et puces trop longs pour être lus d'un coup d'œil."""
    longs = [b.split() for b in en_blocs(texte) if not b.lstrip().startswith("|") and len(b.split()) > limite]
    if not longs:
        return []
    debuts = " / ".join(" ".join(mots[:6]) + "…" for mots in longs)
    return [f"{len(longs)} paragraphe(s) ou puce(s) de plus de {limite} mots, à aérer : {debuts}"]
