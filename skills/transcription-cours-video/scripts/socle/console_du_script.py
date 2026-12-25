"""Entrée et sortie de la console : UTF-8 partout, et l'erreur qui arrête un script.

L'importer suffit à passer la console en UTF-8 : tout point d'entrée le fait, directement ou non.
"""

import sys

for flux in (sys.stdin, sys.stdout, sys.stderr):
    if hasattr(flux, "reconfigure"):
        flux.reconfigure(encoding="utf-8")


def erreur(message):
    sys.exit(f"ERREUR : {message}")
