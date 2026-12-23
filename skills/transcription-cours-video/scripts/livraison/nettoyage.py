"""Le nettoyage du dossier de travail : la vidéo seulement, jamais l'audio."""

from pathlib import Path


def nettoyer(dossier):
    """Ne touche qu'aux vidéos que le skill a lui-même mises dans travail/."""
    travail = Path(dossier) / "travail"
    retires = [f for motif in ("video.*", "video-*.*") for f in travail.glob(motif)]
    for f in retires:
        f.unlink()
    return [f.name for f in retires]
