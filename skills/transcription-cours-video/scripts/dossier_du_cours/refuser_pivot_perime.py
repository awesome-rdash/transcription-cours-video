"""Refus d'exporter un pivot.json plus ancien que le cours : le document sortirait sans ses derniers changements."""

from pathlib import Path

from dossier_du_cours.retours_en_attente import ecoute_en_attente
from socle.console import erreur


def refuser_pivot_perime(dossier):
    dossier = Path(dossier)
    travail = dossier / "travail"
    sources = [f for fin in ("redige.md", "resume.md", "corrections.jsonl") for f in travail.glob(f"lots/*.{fin}")]
    sources += [travail / nom for nom in ("infos.json", "diapos.json", "sources-consultees.json")]
    # Écouter sans rien écrire ne change pas le document, même si la page note où on en est.
    # shortcut: écouter encore après une note déjà connue du pivot fait aussi refuser ; à revoir si cela gêne.
    if ecoute_en_attente(travail):
        sources.append(travail / "ecoute.json")
    assemble_le = (dossier / "pivot.json").stat().st_mtime
    if recents := [f.name for f in sources if f.exists() and f.stat().st_mtime > assemble_le]:
        erreur(
            f"le cours a changé depuis son assemblage ({', '.join(recents)}) : relancer l'assemblage, puis l'export. "
            "Des retours de la page d'écoute n'entrent dans le texte que par la commande « reprendre »."
        )
