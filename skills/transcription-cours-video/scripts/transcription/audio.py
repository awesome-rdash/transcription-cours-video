"""L'audio du cours, tel que le modèle le lit."""

from pathlib import Path

from socle.console import erreur

HZ = 16000


def lire_audio(dossier):
    fichiers = [f for f in (Path(dossier) / "travail").glob("audio.*")]
    if not fichiers:
        erreur("pas d'audio dans travail/ : lancer d'abord 1-recuperer-video.py audio.")
    from faster_whisper.audio import decode_audio

    # shortcut: tout l'audio en mémoire (environ 230 Mo par heure), à découper au-delà de 10 h.
    return decode_audio(str(fichiers[0]), sampling_rate=HZ)
