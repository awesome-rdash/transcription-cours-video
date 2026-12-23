"""Le tableau des corrections, écrit dans corrections.md."""

from cours.corrections import TYPES, justifier
from socle.temps import hms


def tableau_corrections(corrections):
    blocs = []
    for type_, titre in TYPES.items():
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
