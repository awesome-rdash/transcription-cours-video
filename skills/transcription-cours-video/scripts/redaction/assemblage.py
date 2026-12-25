"""L'assemblage des lots rédigés dans pivot.json, seul fichier lu par les exports."""

from cours.corrections import TYPES
from phase2b.pivot.assembler_pivot import ecrire_pivot
from socle.console import erreur


def assembler(c):
    """Vérifie que rien ne manque, puis réunit les lots rédigés."""
    manquants = [f.name for s in ("redige.md", "resume.md") for f in c.morceaux(s) if not f.exists()]
    if manquants or not c.lots:
        resume = " Le résumé s'écrit après la relecture (étape 5c)." if any("resume" in m for m in manquants) else ""
        erreur("il manque : " + (", ".join(manquants) or "les lots") + "." + resume)
    for x in c.corrections():
        if x.get("type") not in TYPES:
            erreur(f"type de correction inconnu : {x}")
    if raison := ecrire_pivot(c):
        erreur(f"pivot.json pas écrit : {raison}. Corriger, puis relancer l'assemblage.")
    print("Écrit : pivot.json.")
