"""Refus d'exporter un pivot.json plus ancien que le cours : le document sortirait sans ses derniers changements."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.retours_en_attente import ecoute_en_attente
from socle.console_du_script import erreur


def refuser_pivot_perime(dossier):
    c = chemins_du_cours(dossier)
    sources = [f for fin in ("redige.md", "resume.md", "corrections.jsonl") for f in c.lots.glob(f"*.{fin}")]
    sources += [c.fiche, c.diapos, c.sources_consultees, *c.heures.glob("*.json")]
    # Écouter sans rien écrire ne change pas le document, même si la page note où on en est.
    # shortcut: écouter encore après une note déjà connue du pivot fait aussi refuser ; à revoir si cela gêne.
    if ecoute_en_attente(dossier):
        sources.append(c.ecoute)
    assemble_le = c.pivot.stat().st_mtime
    if recents := [f.name for f in sources if f.exists() and f.stat().st_mtime > assemble_le]:
        erreur(
            f"le cours a changé depuis son assemblage ({', '.join(recents)}) : relancer l'assemblage, puis l'export. "
            "Des retours de la page d'écoute n'entrent dans le texte que par la commande « reprendre »."
        )
