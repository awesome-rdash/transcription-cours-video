"""Noms sûrs et noms abrégés."""

import re
import unicodedata


def slug(texte, longueur=50):
    """Nom de fichier sûr partout : ASCII, minuscules, tirets."""
    ascii_ = unicodedata.normalize("NFKD", texte or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")[:longueur].strip("-")


def couper(texte, longueur):
    """Au plus `longueur` caractères, à la fin d'un mot. Sans longueur, tout le texte."""
    if longueur is None or len(texte) <= longueur:
        return texte
    return texte[: longueur + 1].rpartition(" ")[0].rstrip(" ,;:-")
