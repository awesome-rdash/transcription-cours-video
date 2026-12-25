"""Passer de l'instant du cours à l'instant de la vidéo, et l'inverse."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from socle.fichiers_de_donnees import lire_json


def lire_sources(dossier, video):
    """Vidéos et leur calage sur l'audio : [début dans le cours, début dans la vidéo, fin dans le cours]."""
    if video:
        return [{"fichier": video, "segments": [[0, 0, float("inf")]]}]
    chemins = chemins_du_cours(dossier)
    recues = (lire_json(chemins.horodatages) or {}).get("videos") or []
    return [{**v, "fichier": chemins.sources / v["fichier"]} for v in recues]


def placer(t, sources):
    """Instant du cours vers (numéro de vidéo, instant dans cette vidéo)."""
    for i, v in enumerate(sources):
        for c, dans_video, f in v["segments"]:
            if c <= t <= f:
                return i, t - c + dans_video
    return None


def dernier_visible(debut, t, sources):
    """t s'il est filmé, sinon le dernier instant filmé depuis le début de la diapo."""
    if placer(t, sources):
        return t
    return max((f - 0.1 for v in sources for c, _, f in v["segments"] if debut < f <= t), default=t)


def vers_cours(t, segments):
    """Instant de la vidéo vers instant du cours ; None pour ce qui a été coupé au montage."""
    return next((t - v + c for c, v, f in segments if v <= t <= v + f - c), None)
