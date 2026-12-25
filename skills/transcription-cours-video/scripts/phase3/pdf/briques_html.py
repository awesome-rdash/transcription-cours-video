"""Petites briques HTML : texte échappé, nombre et son mot, énumération, lien."""

import re
from html import escape


def texte(valeur):
    return escape(str(valeur)) if valeur else ""


def insecable(valeur):
    """Un nom de modèle ne se coupe pas à ses tirets."""
    return f'<span class="insecable">{texte(valeur)}</span>' if valeur else ""


def compter(n, mot):
    return f"{n} {mot}{'s' if n > 1 else ''}"


def enumerer(valeurs, separateur):
    """Une liste, ou un texte déjà écrit."""
    return texte(separateur.join(valeurs) if isinstance(valeurs, list) else valeurs)


def lien(url, titre=None):
    adresse, visible = escape(url or ""), escape(titre or url or "")
    return f'<a href="{adresse}">{visible}</a>' if re.match(r"https?://", url or "") else visible
