"""Le sens des signes et des encadrés, en tête du texte rédigé."""

from pdf.contenu import icone
from pdf.reperes import ENCADRES, REPERE_ORAL, REPERES


def legende(cours):
    """Sans image de diapo, la distinction oral / diapo n'a pas de sens."""
    oral = [REPERE_ORAL] if any(d.get("image") for d in cours.diapos) else []
    return f'<div class="reperes">{reperes(REPERES + oral)}</div>'


def reperes(liste):
    icones = set(ENCADRES.values())
    return "".join(f"<div><span>{icone(s) if s in icones else s}</span><p>{sens}</p></div>" for s, sens in liste)
