"""L'audio du cours, tel que le modèle le lit."""

from sources_du_cours.trouver_audio import audio_du_cours

HZ = 16000


def lire_audio(dossier):
    fichier = audio_du_cours(dossier)
    from faster_whisper.audio import decode_audio

    # shortcut: tout l'audio en mémoire (environ 230 Mo par heure), à découper au-delà de 10 h.
    return decode_audio(str(fichier), sampling_rate=HZ)
