"""Le texte rédigé d'un lot, découpé en blocs modifiables, puis recollé à l'identique."""

import re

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
