"""Ce que le document ne contient pas : passage inaudible, enregistrement coupé."""

import re

HEURE = r"\d{1,2}:\d\d(?::\d\d)?"
MOMENT = rf"(?:(?:vers|de|à|après)\s+)?{HEURE}(?:\s*(?:-|,|et|à)\s*(?:vers\s+)?{HEURE})*(?:\s+environ)?"
SANS_HEURE = re.compile(r"\b(?:questions?|réponses?|mots?)\b.*(?:audible|compris|hors micro)", re.I | re.S)


def manques(infos):
    """Phrase affichée dans les fichiers et le PDF, vide si rien ne manque."""
    notes = infos.get("manques") or []
    notes = [notes] if isinstance(notes, str) else notes
    return " ; ".join(dict.fromkeys(sans_heures(n).strip().removesuffix(".") for n in notes))


def sans_heures(note):
    """Question ou mot inaudible : on dit que c'est le cas, pas à quelles heures. Une coupure garde la sienne."""
    if not SANS_HEURE.search(note):
        return note
    note = re.sub(rf"\s*\({MOMENT}\)", "", note, flags=re.I)
    note = re.sub(rf"^{MOMENT}\s*:?\s*", "", note, flags=re.I)
    note = re.sub(rf"\s*:\s*{MOMENT}(?=\.?$)", "", note, flags=re.I)
    note = re.sub(rf",?\s+vers\s+{MOMENT}(?![^(]*\))", "", note, flags=re.I)
    return note[:1].upper() + note[1:]
