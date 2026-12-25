"""Le nom de l'image d'une diapo : numéro, minute, titre."""

from socle.horodatages_affiches import hms
from socle.nom_de_fichier_sur import slug


def nom_image(d):
    return f"{d['n']:03d}_{hms(d['debut'], '-')}_{slug(d.get('titre')) or 'sans-titre'}.png"
