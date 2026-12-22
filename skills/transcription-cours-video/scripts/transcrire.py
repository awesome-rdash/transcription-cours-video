"""Transcription locale avec faster-whisper, qui reprend après une coupure.

    transcrire.py tester <cours> [--appareil cpu|cuda] [--debut S]   90 s : qualité et durée estimée
    transcrire.py lancer <cours> [--appareil cpu|cuda]               cours entier, ou suite d'un cours coupé

Options : --modele large-v3-turbo, --langue fr (détectée sinon), --mots "terme, nom propre, ..."
Chaque passage est écrit dans travail/segments.jsonl dès qu'il est prêt.
"""
import argparse
import json
import os
import platform
import sys
import time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from commun import MAISON, ecrire, ecrire_json, erreur, hms, lire_json, lire_jsonl

HZ = 16000


def point_de_reprise(passages):
    return passages[-1]["fin"] if passages else 0.0


def en_phrases(segments):
    """Coupe les passages de 30 s aux fins de phrase et aux silences, d'après l'heure de chaque mot."""
    for segment in segments:
        if not segment.words:
            yield segment
            continue
        mots = []
        for mot in segment.words:
            if mots:
                duree, fin = mots[-1].end - mots[0].start, mots[-1].word.strip()[-1:]
                if mot.start - mots[-1].end > 1.5 or (fin in ".?!…" and duree > 4) or (fin in ",;:" and duree > 15) or duree > 25:
                    yield SimpleNamespace(start=mots[0].start, end=mots[-1].end, text="".join(m.word for m in mots))
                    mots = []
            mots.append(mot)
        yield SimpleNamespace(start=mots[0].start, end=mots[-1].end, text="".join(m.word for m in mots))


def ecrire_au_fil(chemin, passages, decalage, suivi=None):
    """Ajoute les passages un par un, chacun écrit sur le disque avant le suivant."""
    n = 0
    with open(chemin, "a", encoding="utf-8", newline="\n") as f:
        for p in passages:
            texte = p.text.strip()
            if not texte:
                continue
            ligne = {"debut": round(float(p.start) + decalage, 2), "fin": round(float(p.end) + decalage, 2), "texte": texte}
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
            n += 1
            if suivi:
                suivi(ligne)
    return n


def reparer(chemin):
    """Retire une dernière ligne coupée en plein milieu, sinon la suite s'y collerait."""
    passages = lire_jsonl(chemin)
    if passages:
        ecrire(chemin, "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in passages))
    elif Path(chemin).exists():
        Path(chemin).unlink()
    return passages


def charger_nvidia():
    """Les bibliothèques installées par pip ne sont pas trouvées toutes seules."""
    import ctypes
    import importlib.util
    spec = importlib.util.find_spec("nvidia")
    for racine in spec.submodule_search_locations if spec else []:
        if os.name == "nt":
            for d in Path(racine).glob("*/bin"):
                os.add_dll_directory(str(d))
                os.environ["PATH"] = f"{d}{os.pathsep}{os.environ['PATH']}"
        else:
            for so in sorted(Path(racine).glob("*/lib/*.so*")):
                try:
                    ctypes.CDLL(str(so), mode=ctypes.RTLD_GLOBAL)
                except OSError:
                    pass


def charger_modele(nom, appareil, reglages):
    if appareil == "cuda":
        charger_nvidia()
    from faster_whisper import BatchedInferencePipeline, WhisperModel
    calcul = "int8_float16" if appareil == "cuda" else "int8"
    coeurs = reglages.get("coeurs") or os.cpu_count() or 4
    return BatchedInferencePipeline(WhisperModel(nom, device=appareil, compute_type=calcul, cpu_threads=coeurs))


def options(etat, reglages):
    # Heure de chaque mot plutôt que « without_timestamps=False », qui perdait 6 % des mots à l'essai.
    return {"language": etat.get("langue"), "batch_size": reglages.get("lots", 4), "hotwords": etat.get("mots_donnes") or None, "word_timestamps": True}


def materiel(appareil):
    if appareil == "cuda":
        import subprocess
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True)
        return f"carte graphique {r.stdout.strip()}"
    nom = platform.processor() or platform.machine()
    if os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
            nom = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
    return f"processeur {nom}, {os.cpu_count()} cœurs logiques"


def lire_audio(dossier):
    fichiers = [f for f in (Path(dossier) / "travail").glob("audio.*")]
    if not fichiers:
        erreur("pas d'audio dans travail/ : lancer d'abord recuperer.py audio.")
    from faster_whisper.audio import decode_audio
    # shortcut: tout l'audio en mémoire (environ 230 Mo par heure), à découper au-delà de 10 h.
    return decode_audio(str(fichiers[0]), sampling_rate=HZ)


def tester(dossier, etat, appareil, reglages, debut):
    audio = lire_audio(dossier)
    total = len(audio) / HZ
    debut = min(total / 3 if debut is None else debut, max(total - 90, 0))
    extrait = audio[int(debut * HZ):int((debut + 90) * HZ)]
    modele = charger_modele(etat["modele"], appareil, reglages)
    t = time.time()
    passages, infos = modele.transcribe(extrait, **options(etat, reglages))
    for p in en_phrases(passages):
        print(f"[{hms(debut + p.start)}] {p.text.strip()}")
    calcul = time.time() - t
    vitesse = len(extrait) / HZ / calcul
    print(f"\nLangue : {infos.language}. {materiel(appareil)}.")
    print(f"{len(extrait) / HZ:.0f} s d'audio en {calcul:.0f} s. Cours de {hms(total)} : environ {total / vitesse / 60:.0f} min de calcul.")


def lancer(dossier, etat, appareil, reglages):
    travail = Path(dossier) / "travail"
    segments, fiche = travail / "segments.jsonl", travail / "transcription.json"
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
        etat.update(etat="en cours", logiciel=f"faster-whisper {faster_whisper.__version__}", materiel=materiel(appareil),
                    appareil=appareil, duree_audio=round(total))
        ecrire_json(fiche, etat)
        t = time.time()
        deja = etat.get("calcul_s", 0)
        jalon = [t]

        def suivi(p):
            if time.time() - jalon[0] > 60:
                jalon[0] = time.time()
                etat["calcul_s"] = round(deja + time.time() - t)
                ecrire_json(fiche, etat)
                print(f"{hms(p['fin'])} / {hms(total)} ({100 * p['fin'] / total:.0f} %)", flush=True)

        try:
            modele = charger_modele(etat["modele"], appareil, reglages)
            suite, infos = modele.transcribe(audio[int(depart * HZ):], **options(etat, reglages))
            etat["langue"] = infos.language
            ecrire_au_fil(segments, en_phrases(suite), depart, suivi)
            etat["calcul_s"] = round(deja + time.time() - t)
            break
        except Exception as e:
            if appareil == "cpu":
                raise
            print(f"Carte graphique abandonnée ({e}). Suite sur processeur.", flush=True)
            etat["calcul_s"] = round(deja + time.time() - t)
            appareil = "cpu"
    passages = lire_jsonl(segments)
    if not passages:
        erreur("aucune parole trouvée dans l'audio.")
    etat.update(etat="fini", mots=sum(len(p["texte"].split()) for p in passages), date=datetime.now().astimezone().isoformat(timespec="minutes"))
    ecrire_json(fiche, etat)
    print(f"Fini : {len(passages)} passages, {etat['mots']} mots, {etat.get('calcul_s', 0) / 60:.0f} min de calcul.")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("action", choices=["tester", "lancer"])
    a.add_argument("dossier")
    a.add_argument("--appareil", choices=["cpu", "cuda"])
    a.add_argument("--modele")
    a.add_argument("--langue")
    a.add_argument("--mots")
    a.add_argument("--debut", type=float)
    a = a.parse_args()
    reglages = lire_json(MAISON / "reglages.json", {})
    # Une reprise garde les choix du premier lancement.
    etat = lire_json(Path(a.dossier) / "travail" / "transcription.json", {})
    etat["modele"] = etat.get("modele") or a.modele or "large-v3-turbo"
    etat["langue"] = etat.get("langue") or a.langue
    etat["mots_donnes"] = a.mots or etat.get("mots_donnes")
    appareil = a.appareil or reglages.get("appareil") or "cpu"
    if a.action == "tester":
        tester(a.dossier, etat, appareil, reglages, a.debut)
    else:
        lancer(a.dossier, etat, appareil, reglages)
