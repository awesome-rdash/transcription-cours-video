"""Le texte rédigé d'un lot, découpé en blocs modifiables, puis recollé à l'identique."""

import re

from socle.console_du_script import erreur
from texte_de_travail.marques_du_texte import MARQUE

FIXES = re.compile(r"(^## .+$|\{\{diapo \d+\}\})", re.M)  # ce que la page montre sans laisser le modifier


def morceaux(lot):
    """Blocs de texte aux rangs pairs, titres et marques de diapo aux rangs impairs."""
    return FIXES.split(lot.with_name(f"{lot.stem}.redige.md").read_text(encoding="utf-8-sig"))


def remplacer(morceau, texte):
    """Garde les lignes vides autour du bloc : seul le texte change."""
    corps, texte = morceau.strip(), texte.strip()
    if corps:
        debut = morceau.index(corps)
        return morceau[:debut] + texte + morceau[debut + len(corps) :]
    return f"\n\n{texte}\n\n" if texte else morceau


def texte_actuel(c, bloc):
    """Texte d'un bloc « 03:4 » (lot, rang) dans le fichier, ou None s'il n'existe plus."""
    nom, rang = bloc.split(":")
    lot = next((f for f in c.lots if f.stem == nom), None)
    parties = morceaux(lot) if lot else []
    return parties[int(rang)].strip() if int(rang) < len(parties) and int(rang) % 2 == 0 else None


def blocs_par_diapo(c):
    """{diapo: ([titre de partie], [(repère du bloc, texte)])}, dans l'ordre du texte."""
    rangement = {d["n"]: ([], []) for d in c.diapos}
    diapo, titres = c.diapos[0]["n"], []
    for lot in c.lots:
        sous_diapo = False
        for rang, morceau in enumerate(morceaux(lot)):
            if m := MARQUE.fullmatch(morceau):
                diapo = int(m[1])
                if diapo not in rangement:
                    erreur(f"{lot.stem}.redige.md cite la diapo {diapo}, qui n'existe pas : lancer « controler ».")
                rangement[diapo][0].extend(titres)
                titres, sous_diapo = [], True
            elif rang % 2:
                titres.append(morceau.removeprefix("## "))
                sous_diapo = False
            elif morceau.strip() or sous_diapo:  # une diapo sans texte doit pouvoir en recevoir
                rangement[diapo][1].append((f"{lot.stem}:{rang}", morceau.strip()))
    return rangement
