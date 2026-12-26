"""Vérifie les heures rendues par l'agent, puis les garde dans travail/heures/NN.json."""

from itertools import combinations, groupby

from phase2b.heures.notation_des_heures import lire_notes
from phase2b.heures.retrouver_heures import (
    blocs_du_cours,
    heures_notees,
    lignes_par_diapo,
    rangs_dits,
    retrouver_heures,
)
from socle.fichiers_de_donnees import ecrire_json
from socle.horodatages_affiches import hms

SANS_TEXTE = 60  # secondes de parole sans aucun paragraphe, à partir desquelles un oubli est probable


def noter(c, lot, reponse):
    """Rend ([à corriger], [à regarder]). Rien n'est écrit s'il y a quelque chose à corriger."""
    tous = blocs_du_cours(c)
    blocs = [b for b in tous if b["lot"] == lot]
    par_diapo = lignes_par_diapo(c, lot)
    lignes = [x for siennes in par_diapo.values() for x in siennes]
    notes, erreurs = lire_notes(reponse, lignes)
    connues = {b["id"] for b in blocs}
    erreurs += [f"{x} : pas un paragraphe de ce lot" for x in notes if x not in connues]
    # Ce que l'agent ne redit pas garde son heure.
    heures = {**retrouver_heures(tous, heures_notees(c)), **notes}
    erreurs += [f"{b['id']} : manque" for b in blocs if b["id"] not in heures]
    dits = {b["id"]: rangs_dits(lignes, heures.get(b["id"], [])) for b in blocs}
    erreurs += doubles(dits, lignes)
    if erreurs:
        return erreurs, []
    gardees = [{"diapo": b["diapo"], "texte": b["texte"], "moments": heures[b["id"]]} for b in blocs]
    ecrire_json(c.chemins.heures / f"{lot}.json", gardees)
    diapos = [n for n, siennes in par_diapo.items() for _ in siennes]
    return [], [*mal_places(blocs, dits, diapos), *oublis(dits, lignes)]


def doubles(dits, lignes):
    """Une ligne partagée se coupe entre ses paragraphes. Deux de suite feraient clignoter le texte."""
    for (a, siens), (b, autres) in combinations(dits.items(), 2):
        communs = sorted(set(siens) & set(autres))
        if any(k + 1 in communs for k in communs):
            debut, fin = (hms(lignes[k][0]) for k in (communs[0], communs[-1]))
            yield f"{a} et {b} : tous les deux de {debut} à {fin}, une seule ligne peut être partagée"


def mal_places(blocs, dits, diapos):
    for b in blocs:
        if not dits[b["id"]] and b["texte"].lstrip("-* ").startswith("🗣"):
            yield f"{b['id']} : « non dit », alors que 🗣 veut dire qu'il a été dit"
        loin = {n for k in dits[b["id"]] if abs((n := diapos[k]) - b["diapo"]) > 1}
        if loin:
            yield f"{b['id']} : dit sous la diapo {', '.join(map(str, sorted(loin)))}, loin de la sienne"


def oublis(dits, lignes):
    pris = {k for rangs in dits.values() for k in rangs}
    for prise, suite in groupby(range(len(lignes)), key=lambda k: k in pris):
        rangs = list(suite)
        debut, fin = lignes[rangs[0]][0], lignes[rangs[-1]][1]
        if not prise and fin - debut > SANS_TEXTE:
            yield f"de {hms(debut)} à {hms(fin)} : aucun paragraphe"
