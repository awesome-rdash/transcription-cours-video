"""Les paragraphes d'une diapo, et quand chacun est dit : ceux dont les mots sont dans les paroles."""

import math
import re
import unicodedata
from collections import Counter
from itertools import groupby

from texte_de_travail.decouper_en_paragraphes import paragraphes

# L'oral suit d'ordinaire le texte. Un complément dit au milieu d'une liste est pourtant écrit après elle.
SAUT, RETOUR = 1, 3


def blocs(diapo):
    """[{id, texte, passages}]. Sans mot reconnu, `passages` est vide : jamais d'heure inventée."""
    textes, paroles = [p for _, p in paragraphes(diapo["texte"])], diapo["paroles"]
    passages = [[] for _ in textes]
    dits = [(i, p) for i, p in zip(caler(textes, [p[2] for p in paroles]), paroles) if i is not None]
    for i, suite in groupby(dits, key=lambda x: x[0]):
        suite = list(suite)
        passages[i].append([suite[0][1][0], suite[-1][1][1]])
    return [
        {"id": f"d{diapo['n']}-b{k + 1}", "texte": t, "passages": p} for k, (t, p) in enumerate(zip(textes, passages))
    ]


def caler(textes, paroles):
    """Le rang du paragraphe que dit chaque parole, ou None."""
    if not textes or not paroles:
        return [None] * len(paroles)
    notes = noter([Counter() if t.startswith("## ") else Counter(mots(t)) for t in textes], paroles)
    rangs, chemins, venus = range(len(textes)), [notes[0]], []
    for note in notes[1:]:
        avant = chemins[-1]
        venu = [max(rangs, key=lambda de: avant[de] - cout(de, vers)) for vers in rangs]
        chemins.append([avant[de] - cout(de, vers) + note[vers] for vers, de in enumerate(venu)])
        venus.append(venu)
    chemin = [max(rangs, key=lambda i: chemins[-1][i])]
    for venu in reversed(venus):
        chemin.append(venu[chemin[-1]])
    return [i if note[i] else None for i, note in zip(reversed(chemin), notes)]


def cout(de, vers):
    return RETOUR if vers < de else SAUT if vers > de + 1 else 0


def noter(comptes, paroles):
    """Pour chaque parole, ce que chaque paragraphe a de ses mots. Un mot rare dans la diapo compte plus."""
    presents = Counter(m for c in comptes for m in c)
    poids = {m: math.log(1 + len(comptes) / k) for m, k in presents.items()}
    return [[sum(poids[m] for m in dits if m in c) for c in comptes] for dits in (set(mots(p)) for p in paroles)]


def mots(texte):
    """Les nombres, et le début des mots de quatre lettres ou plus, sans accent : un pluriel ne gêne pas."""
    plat = unicodedata.normalize("NFD", texte.lower()).encode("ascii", "ignore").decode()
    return [m[:6] for m in re.findall(r"\d+|[a-z]{4,}", plat)]
