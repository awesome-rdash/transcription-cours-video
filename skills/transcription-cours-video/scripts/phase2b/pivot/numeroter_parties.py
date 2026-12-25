"""Le numéro de chaque partie, écrit une seule fois dans son titre : les exports le reprennent sans rien calculer."""

import re
from collections import defaultdict, deque

TITRE = re.compile(r"^## (.+)", re.M)
NUMERO = re.compile(r"^## \d+\. ", re.M)


def numeroter_parties(diapos, resume):
    """Rend le résumé. Une partie s'y retrouve par son nom ; un titre que le texte n'a pas reste sans numéro."""
    numeros, rang = defaultdict(deque), 0

    def numeroter(titre):
        nonlocal rang
        rang += 1
        numeros[titre.strip()].append(rang)
        return f"{rang}. {titre}"

    for d in diapos:
        d["parties"] = [numeroter(t) for t in d["parties"]]
        d["texte"] = TITRE.sub(lambda m: f"## {numeroter(m[1])}", d["texte"])

    def retrouver(m):
        file = numeros.get(m[1].strip())
        return f"## {file.popleft()}. {m[1]}" if file else m[0]

    return TITRE.sub(retrouver, resume)


def sans_numero(texte):
    """Le texte tel qu'il était avant la numérotation. Une liste numérotée n'est pas touchée."""
    return NUMERO.sub("## ", texte)
