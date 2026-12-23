"""Noms de fichiers sûrs."""

import re
import unicodedata


def slug(texte, longueur=50):
    """Nom de fichier sûr partout : ASCII, minuscules, tirets."""
    ascii_ = unicodedata.normalize("NFKD", texte or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")[:longueur].strip("-")
