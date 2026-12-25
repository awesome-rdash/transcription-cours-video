"""Lister les vidéos d'une source (YouTube, dossier ou fichier), sans rien télécharger."""

from datetime import datetime
from pathlib import Path

from phase1.recuperation.acces_youtube import est_youtube, lister_youtube
from socle.console_du_script import erreur

MEDIAS = {
    ".mp4",
    ".mkv",
    ".webm",
    ".mov",
    ".avi",
    ".m4v",
    ".mp3",
    ".m4a",
    ".wav",
    ".ogg",
    ".opus",
    ".flac",
    ".aac",
    ".wma",
}


def decrire_fichier(fichier):
    import av

    with av.open(str(fichier)) as c:
        duree = c.duration / 1e6 if c.duration else None
    date = datetime.fromtimestamp(fichier.stat().st_mtime).date().isoformat()
    return {"titre": fichier.stem, "date": date, "duree": duree, "fichier": str(fichier.resolve())}


def lister(source):
    """Titre, date, durée et adresse ou chemin de chaque vidéo, sans rien télécharger."""
    if est_youtube(source):
        return lister_youtube(source)
    chemin = Path(source).expanduser()
    if not chemin.exists():
        erreur(f"introuvable : {source}")
    fichiers = [chemin] if chemin.is_file() else sorted(f for f in chemin.rglob("*") if f.suffix.lower() in MEDIAS)
    return [decrire_fichier(f) for f in fichiers]
