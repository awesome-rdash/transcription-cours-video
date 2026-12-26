"""« d19-b3 : 44:35 à 44:44, 47:10 » : comment l'agent note les lignes où un paragraphe est dit.

Une heure est celle qui ouvre une ligne ; la seconde est celle de la dernière ligne comprise.
"""

import re

from phase2b.heures.retrouver_heures import rangs_dits
from socle.horodatages_affiches import hms

NOTE = re.compile(r"^\W*(d\d+-b\d+)\W*? : (.+)$", re.M)
NON_DIT = "non dit"


def en_heures(lignes, moments):
    if not moments:
        return NON_DIT
    plages = []
    for moment in moments:
        rangs = rangs_dits(lignes, [moment])
        bornes = dict.fromkeys(hms(lignes[k][0]) for k in (rangs[0], rangs[-1])) if rangs else [hms(moment[0])]
        plages.append(" à ".join(bornes))
    return ", ".join(plages)


def lire_notes(reponse, lignes):
    """({id: [[début, fin]]}, [erreur]). Une heure qui n'ouvre aucune ligne est refusée, jamais rapprochée d'office."""
    # Deux passages très courts peuvent s'ouvrir à la même seconde : du premier au dernier.
    premieres = {hms(x[0]): x[0] for x in reversed(lignes)}
    dernieres = {hms(x[0]): x[1] for x in lignes}
    notes, erreurs = {}, []
    for id_, valeur in NOTE.findall(reponse):
        if id_ in notes:
            erreurs.append(f"{id_} : noté deux fois, tout mettre sur une ligne")
        notes[id_] = []
        if valeur.strip() == NON_DIT:
            continue
        for plage in valeur.split(","):
            bornes = [x.strip() for x in plage.split(" à ")]
            if inconnues := [x for x in bornes if x not in premieres]:
                erreurs.append(f"{id_} : {', '.join(inconnues)} n'ouvre aucune ligne")
            elif len(bornes) > 2 or premieres[bornes[0]] > premieres[bornes[-1]]:
                erreurs.append(f"{id_} : « {plage.strip()} » ne se lit pas du début à la fin")
            else:
                notes[id_].append([premieres[bornes[0]], dernieres[bornes[-1]]])
    return notes, erreurs
