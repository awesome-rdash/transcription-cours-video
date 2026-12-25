"""Supprimer la vidéo d'un cours, si la personne ne la garde pas. Jamais l'audio."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours


def nettoyer(dossier):
    """Ne touche qu'aux vidéos que le skill a lui-même mises dans sources/."""
    retires = chemins_du_cours(dossier).videos()
    for f in retires:
        f.unlink()
    return [f.name for f in retires]
