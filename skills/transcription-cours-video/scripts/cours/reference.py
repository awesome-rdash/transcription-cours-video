"""Une source citée, « organisme, titre, année » : où se trouve le nom du document, pour le mettre en italique."""

import re

# Virgules hors parenthèses et guillemets.
VIRGULE = re.compile(r", (?![^(]*\))(?![^«]*»)")
MOIS = "janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre"
# Entre l'organisme et le titre : une personne, un sigle, une version du site.
AUTEUR = re.compile(
    r"(?:[A-ZÉ]\.-?)+ [A-ZÉ][\w'-]+|[A-Z]\w*[A-Z]\w*(?: et [A-Z]\w*[A-Z]\w*)?(?: \(.*\))?|"
    r"(?:version|édition) (?:professionnelle|grand public)"
)
PERSONNES = re.compile(r"et (?:al|coll)\.$")
# Ce qui suit le titre : édition, numéro d'item, date, nature du texte.
PRECISION = re.compile(
    rf"\d+e (?:édition|éd\b).*|item \d.*|version (?:\d|du|courte|française).*|synthèse.*|texte court|p\. .*|"
    rf"(?:mise? à jour|actualis\w+|JNI|POST'U|ECN|fiche|{MOIS}|\d+ (?:{MOIS})|\d\d/\d\d/)\D*\d{{4}}.*|\d{{4}}\b.*",
)


def decouper(reference):
    """(avant, nom du document, après). Sans organisme reconnu, le document est le premier morceau."""
    morceaux = VIRGULE.split(reference)
    # Un item seul nomme le document ; après un titre, il le précise.
    titres = [i for i, m in enumerate(morceaux) if i and (m.startswith("item ") or not PRECISION.fullmatch(m))]
    debut = next((i for i in titres if not AUTEUR.fullmatch(morceaux[i])), titres[0] if titres else 0)
    fin = debut + 1
    # Un titre peut contenir des virgules ; après une personne, la suite est la revue.
    if debut and not PERSONNES.search(morceaux[0]):
        while fin < len(morceaux) and not PRECISION.fullmatch(morceaux[fin]):
            fin += 1
    document = ", ".join(morceaux[debut:fin])
    avant = "".join(f"{m}, " for m in morceaux[:debut])
    return avant, document, reference[len(avant) + len(document) :]
