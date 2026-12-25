"""Les lots rédigés, mis bout à bout."""

import re


def joindre(textes):
    """Met les lots bout à bout ; une partie qui continue ne répète pas son titre."""
    sortie, dernier = [], None
    for t in textes:
        t = t.strip()
        m = re.match(r"## .+", t)
        if m and m[0].strip() == dernier:
            t = t[m.end() :].strip()
        titres = re.findall(r"^## .+", t, re.M)
        dernier = titres[-1].strip() if titres else dernier
        sortie.append(t)
    return "\n\n".join(sortie) + "\n"
