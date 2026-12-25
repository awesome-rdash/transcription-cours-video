"""Le PDF du support dont les pages repèrent le texte dans le fichier des cartes."""

import re
from pathlib import Path


def trouver_support(source, pivot):
    """Rend (fichier, nombre de pages, None), ou (None, None, raison)."""
    entrees = pivot["fichiers"]
    supports = [f for f in entrees.get("support", []) if f.lower().endswith(".pdf")]
    # Un cours d'avant la phase « support » a gardé le sien parmi les documents.
    supports = supports or [f for f in entrees.get("documents", []) if re.match(r"Support - .*\.pdf$", Path(f).name)]
    if not supports:
        return None, None, "pas de PDF du support"
    if len(supports) > 1:
        return None, None, "deux PDF de support, un repère de page ne dirait pas duquel"
    fichier = Path(source) / supports[0]
    autres = {d["support"]["fichier"] for d in pivot["diapos"] if d["support"]} - {fichier.name}
    if autres:
        return None, None, f"les pages viennent d'un autre fichier que {fichier.name} : {', '.join(sorted(autres))}"
    if not (pages := compter_pages(fichier)):
        return None, None, f"{fichier.name} ne s'ouvre pas"
    return fichier, pages, None


def compter_pages(fichier):
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    try:
        return len(PdfReader(str(fichier)).pages)
    except (OSError, PyPdfError):
        return None
