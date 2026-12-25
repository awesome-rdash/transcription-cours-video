"""Contrôle de la marque 🗣 : passages qui semblent affichés sur la diapo."""

import re

from phase2b.controles.controler_longueurs import en_blocs
from socle.nom_de_fichier_sur import slug
from texte_de_travail.marques_du_texte import MARQUE


def mots_pleins(texte):
    """Mots qui portent le sens, sans accent ni pluriel : ceux de 4 lettres ou plus, les nombres, « pas » et « non »."""
    mots = slug(texte, None).split("-")
    return {m.rstrip("sx") for m in mots if len(m) > 3 or m.isdigit() or m in ("pas", "non")}


def controler_oral(texte, diapos, dits_par_nature, seuil):
    """Passages 🗣 dont la plupart des mots sont sur la diapo : la marque est sans doute de trop."""
    # Dans ces encadrés, 🗣 porte sur ce que l'intervenant demande ou répond, pas sur les mots, qui peuvent être sur
    # la diapo.
    par_nature = re.compile(rf"\s*\*\*(?:{'|'.join(map(re.escape, dits_par_nature))})\*\*")
    textes = {d["n"]: mots_pleins(d.get("texte") or "") for d in diapos}
    _, *suite = MARQUE.split(texte)
    problemes = []
    for n, partie in zip(map(int, suite[::2]), suite[1::2]):
        for bloc in en_blocs(partie):
            _, _, oral = bloc.partition("🗣")
            mots = mots_pleins(oral)
            if mots and not par_nature.match(oral) and len(mots & textes.get(n, set())) >= seuil * len(mots):
                problemes.append(f"diapo {n}, 🗣 sur un texte qui semble affiché : {' '.join(oral.split()[:6])}…")
    return problemes
