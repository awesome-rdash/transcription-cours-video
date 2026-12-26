"""Petites briques HTML : texte échappé, morceaux réunis, nombre et son mot, lien."""

import re
from html import escape


def texte(valeur):
    return escape(str(valeur)) if valeur else ""


def reunir(separateur, *morceaux):
    """Les morceaux connus seulement."""
    return separateur.join(m for m in morceaux if m)


def insecable(valeur):
    """Un nom de modèle ne se coupe pas à ses tirets."""
    return f'<span class="insecable">{texte(valeur)}</span>' if valeur else ""


def compter(n, mot):
    return f"{n} {mot}{'s' if n > 1 else ''}"


def lien(url, titre=None):
    adresse, visible = escape(url or ""), escape(titre or url or "")
    return f'<a href="{adresse}">{visible}</a>' if re.match(r"https?://", url or "") else visible
