"""Quand chaque paragraphe s'allume pendant l'écoute, d'après les heures notées par les agents."""

from phase2b.heures.retrouver_heures import (
    blocs_du_cours,
    heures_notees,
    lignes_par_diapo,
    rangs_dits,
    retrouver_heures,
)

TROU = 1.5  # secondes de silence entre deux paragraphes : le premier reste allumé
RAPPEL = 8  # secondes : un retour plus court redit une consigne déjà donnée, le texte ne remonte pas


def passages_du_cours(c):
    """({id: [[début, fin]]}, [paragraphe à dater]). Sans aucune heure notée : ({}, None)."""
    notees = heures_notees(c)
    if not notees:
        return {}, None
    blocs = blocs_du_cours(c)
    heures = retrouver_heures(blocs, notees)
    passages, lignes = {}, [ligne for siennes in lignes_par_diapo(c).values() for ligne in siennes]
    for debut, fin, id_ in calculer(lignes, [b["id"] for b in blocs], heures):
        passages.setdefault(id_, []).append([round(debut, 2), round(fin, 2)])
    return passages, [b for b in blocs if b["id"] not in heures]


def calculer(lignes, ordre, heures):
    """[[début, fin, id]], sans chevauchement."""
    rang = {id_: k for k, id_ in enumerate(ordre)}
    dits = [[] for _ in range(len(lignes) + 2)]  # une ligne vide avant et après
    for id_, moments in heures.items():
        for k in rangs_dits(lignes, moments):
            dits[k + 1].append(id_)
    suite = []
    for k, (debut, fin, _) in enumerate(lignes, 1):
        # Une ligne partagée : celui qui parlait déjà, puis l'ordre du texte, puis celui qui continue.
        siens = sorted(dits[k], key=lambda i: ((i in dits[k + 1]) - (i in dits[k - 1]), rang[i]))
        part = (fin - debut) / (len(siens) or 1)
        suite += [[debut + n * part, debut + (n + 1) * part, i] for n, i in enumerate(siens)]
    return reunir(sans_rappel(reunir(suite), rang))


def reunir(suite):
    """Un aparté au milieu d'un paragraphe ne l'éteint pas ; entre deux paragraphes, si."""
    reunis = []
    for debut, fin, id_ in suite:
        if reunis and reunis[-1][2] == id_:
            reunis[-1][1] = fin
            continue
        if reunis and debut - reunis[-1][1] < TROU:
            reunis[-1][1] = debut
        reunis.append([debut, fin, id_])
    return reunis


def sans_rappel(suite, rang):
    vus, gardes = set(), []
    for debut, fin, id_ in suite:
        if id_ in vus and fin - debut < RAPPEL and rang[id_] < rang[gardes[-1][2]]:
            id_ = gardes[-1][2]
        vus.add(id_)
        gardes.append([debut, fin, id_])
    return gardes
