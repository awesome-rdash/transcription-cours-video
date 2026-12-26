"""La fiche d'un lot pour l'agent qui date : ce qui est dit, ligne par ligne, et les paragraphes numérotés."""

from phase2b.heures.notation_des_heures import en_heures
from phase2b.heures.retrouver_heures import (
    blocs_du_cours,
    heures_notees,
    lignes_par_diapo,
    retrouver_heures,
)
from socle.fichiers_de_donnees import ecrire
from socle.horodatages_affiches import hms


def ecrire_fiche(c, lot):
    """Rend (chemin, nombre de paragraphes à dater), ou (None, 0) s'ils le sont tous."""
    tous = blocs_du_cours(c)
    heures = retrouver_heures(tous, heures_notees(c))
    blocs = [b for b in tous if b["lot"] == lot]
    a_dater = [b for b in blocs if b["id"] not in heures]
    if not a_dater:
        return None, 0
    # Un paragraphe peut avoir été dit sous la diapo d'à côté.
    utiles = {b["diapo"] + ecart for b in a_dater for ecart in (-1, 0, 1)}
    texte = [f"# Lot {lot} : {len(a_dater)} paragraphes à dater", ""]
    dits = lignes_par_diapo(c, lot)
    lignes = [ligne for siennes in dits.values() for ligne in siennes]
    deja = {b["id"]: en_heures(lignes, heures[b["id"]]) for b in blocs if b["id"] in heures}
    for d, _ in c.parties:
        if d["n"] in utiles & dits.keys():
            siens = [b for b in blocs if b["diapo"] == d["n"]]
            texte += decrire(d, dits[d["n"]], siens, deja)
    fiche = c.chemins.heures / f"{lot}.a-dater.md"
    ecrire(fiche, "\n".join(texte))
    return fiche, len(a_dater)


def decrire(d, lignes, blocs, deja_notes):
    texte = [f"## diapo {d['n']} · {d.get('titre') or 'sans titre'}", "", "### Ce qui est dit"]
    texte += [f"[{hms(debut)}] {dit}" for debut, _, dit in lignes]
    texte += ["", "### Le texte rédigé"]
    for b in blocs:
        deja = f" (déjà noté : {deja_notes[b['id']]})" if b["id"] in deja_notes else ""
        texte.append(f"<{b['id']}>{deja} {b['texte']}")
    return [*texte, ""]
