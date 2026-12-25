"""Le titre d'une diapo dans un fichier : son numéro, son titre, son moment."""

from socle.horodatages_affiches import hms


def titre_diapo(d):
    return f"{d['n']}. {d.get('titre') or 'Diapo sans titre'} ({hms(d['debut'])})"
