"""Un texte découpé en paragraphes : la page d'écoute les corrige un par un, le pivot donne leur heure."""

import re

PUCE = re.compile(r"[-*] ")  # sans retrait : une sous-puce reste avec sa puce
NUMERO = re.compile(r"\d+\. ")


def paragraphes(texte):
    """[(séparateur, paragraphe)] : mis bout à bout, ils redonnent le texte. Chaque puce compte pour un paragraphe."""
    morceaux, blanc = [], ""
    for ligne in texte.strip().splitlines(keepends=True):
        if not ligne.strip():
            blanc += ligne
            continue
        dernier = morceaux[-1][1] if morceaux else ""
        en_retrait = ligne[0] in " \t" and (PUCE.match(dernier) or NUMERO.match(dernier))
        # Coupée, une liste numérotée recommencerait à 1.
        numerotee = NUMERO.match(ligne) and NUMERO.match(dernier)
        if dernier and (en_retrait or numerotee or not (blanc or PUCE.match(ligne))):
            morceaux[-1][1] += blanc + ligne
        else:
            morceaux.append([blanc, ligne])
        blanc = ""
    trouves, reste = [], ""
    for blanc, p in morceaux:
        trouves.append((reste + blanc, p.rstrip()))
        reste = p[len(p.rstrip()) :]
    return trouves


def paragraphes_numerotes(diapo, texte):
    """[(« d9-b4 », paragraphe)], titres de partie compris."""
    return [(f"d{diapo}-b{rang}", p) for rang, (_, p) in enumerate(paragraphes(texte), 1)]
