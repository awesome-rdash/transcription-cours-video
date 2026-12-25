"""Essai sur 90 s : qualité du texte et durée estimée du cours entier."""

import time

from phase2a.transcription.lire_audio_pour_whisper import HZ, lire_audio
from phase2a.transcription.modele_whisper import charger_modele, materiel, options
from phase2a.transcription.recouper_en_phrases import en_phrases
from socle.horodatages_affiches import hms


def tester(dossier, etat, appareil, reglages, debut):
    """Transcrit 90 s, affiche le texte et la durée estimée du cours entier. N'écrit rien."""
    audio = lire_audio(dossier)
    total = len(audio) / HZ
    debut = min(total / 3 if debut is None else debut, max(total - 90, 0))
    extrait = audio[int(debut * HZ) : int((debut + 90) * HZ)]
    try:
        modele = charger_modele(etat["modele"], appareil, reglages)
        t = time.time()
        passages, infos = modele.transcribe(extrait, **options(etat, reglages))
        for p in en_phrases(passages):
            print(f"[{hms(debut + p.start)}] {p.text.strip()}")
    except Exception as e:
        if appareil == "cpu":
            raise
        print(f"Carte graphique abandonnée ({e}). Essai sur processeur.", flush=True)
        return tester(dossier, etat, "cpu", reglages, debut)
    calcul, duree = time.time() - t, len(extrait) / HZ
    print(f"\nLangue : {infos.language}. Modèle {etat['modele']}, {materiel(appareil)}.")
    print(f"{duree:.0f} s d'audio en {calcul:.0f} s.", end=" ")
    print(f"Cours de {hms(total)} : environ {total * calcul / duree / 60:.0f} min de calcul.")
