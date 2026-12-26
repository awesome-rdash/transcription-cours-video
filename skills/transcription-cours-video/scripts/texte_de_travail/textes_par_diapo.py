"""Le texte rédigé, rangé sous chaque diapo."""

import re

from texte_de_travail.marques_du_texte import MARQUE

# Une marque de diapo, avec les titres de partie qui la précèdent.
OUVERTURE = re.compile(r"((?:^## .+\s+)*)" + MARQUE.pattern, re.M)


def textes_par_diapo(redige):
    """{diapo: ([titre de partie], texte)}. Un titre suivi de texte reste dans le texte : la diapo n'a pas changé."""
    avant, *suite = OUVERTURE.split(redige)
    textes = [
        (int(n), re.findall(r"^## (.+)", titres, re.M), texte.strip())
        for titres, n, texte in zip(suite[::3], suite[1::3], suite[2::3])
    ]
    if avant := avant.strip():  # écrit avant la première marque : rien ne se perd
        n, titres, texte = textes[0]
        textes[0] = n, titres, f"{avant}\n\n{texte}".strip()
    return {n: (titres, texte) for n, titres, texte in textes}
