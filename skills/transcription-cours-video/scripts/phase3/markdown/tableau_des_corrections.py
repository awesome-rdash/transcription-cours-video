"""Le tableau de ce qui a été corrigé, tranché, ou reste ouvert."""

from mise_en_forme.justification_des_points import justifier
from socle.horodatages_affiches import hms

TITRES = {"correction": "Corrections", "doute": "Incertitudes", "ecart": "Écarts avec la ressource"}


def tableau_corrections(corrections):
    blocs = []
    for type_, titre in TITRES.items():
        lignes = [x for x in corrections if x["type"] == type_]
        blocs.append(f"## {titre} ({len(lignes)})\n")
        if not lignes:
            blocs.append("Aucun.\n")
            continue
        blocs.append("| Moment | Sujet | Entendu | Retenu | Justification | Décision |\n|---|---|---|---|---|---|")
        for x in ({**x, "justification": justifier(x)} for x in lignes):
            champs = [str(x.get(k) or "") for k in ("sujet", "origine", "correction", "justification", "decision")]
            cases = [hms(x["t"]), *(v.replace("|", "\\|").replace("\n", " ") for v in champs)]
            blocs.append("| " + " | ".join(cases) + " |")
        blocs.append("")
    return "\n".join(blocs)
