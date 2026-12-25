"""Transcription du cours entier, ou de la suite d'un cours coupé."""

import time
from datetime import datetime

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from phase2a.transcription.lire_audio_pour_whisper import HZ, lire_audio
from phase2a.transcription.modele_whisper import charger_modele, materiel, options
from phase2a.transcription.recouper_en_phrases import en_phrases
from phase2a.transcription.reprendre_transcription import ecrire_au_fil, point_de_reprise, reparer
from socle.chemins_du_skill import SKILL
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire_json, lire_json, lire_jsonl
from socle.horodatages_affiches import hms


def transcrire_la_suite(audio, depart, etat, appareil, reglages, segments, fiche):
    """Un essai, de `depart` à la fin. Le temps de calcul s'ajoute à celui des essais précédents."""
    total = len(audio) / HZ
    debut, deja = time.time(), etat.get("calcul_s", 0)
    dernier_point = debut

    def noter_calcul():
        etat["calcul_s"] = round(deja + time.time() - debut)

    def suivi(passage):
        nonlocal dernier_point
        if time.time() - dernier_point > 60:
            dernier_point = time.time()
            noter_calcul()
            ecrire_json(fiche, etat)
            fin = passage["fin"]
            print(f"{hms(fin)} / {hms(total)} ({100 * fin / total:.0f} %)", flush=True)

    try:
        modele = charger_modele(etat["modele"], appareil, reglages)
        suite, infos = modele.transcribe(audio[int(depart * HZ) :], **options(etat, reglages))
        etat["langue"] = infos.language
        ecrire_au_fil(segments, en_phrases(suite), depart, suivi)
    finally:
        noter_calcul()


def terminer(segments, fiche, etat):
    passages = lire_jsonl(segments)
    if not passages:
        erreur("aucune parole trouvée dans l'audio.")
    etat.update(
        etat="fini",
        mots=sum(len(p["texte"].split()) for p in passages),
        date=datetime.now().astimezone().isoformat(timespec="minutes"),
    )
    ecrire_json(fiche, etat)
    print(f"Fini : {len(passages)} passages, {etat['mots']} mots, {etat.get('calcul_s', 0) / 60:.0f} min de calcul.")


def lancer(dossier, etat, appareil, reglages):
    """Transcrit tout, ou la suite d'un cours coupé. Si la carte graphique échoue, continue sur processeur."""
    chemins = chemins_du_cours(dossier)
    segments, fiche = chemins.segments, chemins.transcription
    if etat.get("etat") == "fini":
        print("Transcription déjà terminée.")
        return
    import faster_whisper

    audio = lire_audio(dossier)
    total = len(audio) / HZ
    while True:
        passages = reparer(segments)
        depart = point_de_reprise(passages)
        if passages:
            print(f"Reprise à {hms(depart)}, {len(passages)} passages déjà écrits.", flush=True)
        if total - depart < 1:
            break
        etat.update(
            etat="en cours",
            version_outil=lire_json(SKILL / "credits.json")["version"],
            logiciel=f"faster-whisper {faster_whisper.__version__}",
            materiel=materiel(appareil),
            appareil=appareil,
            duree_audio=round(total),
        )
        ecrire_json(fiche, etat)
        try:
            transcrire_la_suite(audio, depart, etat, appareil, reglages, segments, fiche)
            break
        except Exception as e:
            if appareil == "cpu":
                raise
            print(f"Carte graphique abandonnée ({e}). Suite sur processeur.", flush=True)
            appareil = "cpu"
    terminer(segments, fiche, etat)
