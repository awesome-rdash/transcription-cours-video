"""Le nom court que Windows donne à un fichier : sans lui, un ancien programme n'ouvre pas un chemin trop long."""

import os


def donne_un_nom_court(chemin):
    """Essaie avec un fichier vide à cet endroit, retiré aussitôt : certains disques n'en donnent pas."""
    if os.name != "nt":
        return True  # la limite n'existe que sous Windows
    import ctypes

    essai = chemin.with_name(chemin.stem + ".essai")
    try:
        essai.touch()
    except OSError:  # Windows refuse ici les chemins longs
        return False
    try:
        tampon = ctypes.create_unicode_buffer(1024)
        ctypes.windll.kernel32.GetShortPathNameW(f"\\\\?\\{essai}", tampon, len(tampon))
        return tampon.value.rpartition("\\")[2] not in ("", essai.name)
    finally:
        essai.unlink()
