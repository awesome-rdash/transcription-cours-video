"""Transcription locale avec faster-whisper, qui reprend après une coupure.

    transcrire.py tester <cours> [--appareil cpu|cuda] [--debut S]   90 s : qualité et durée estimée
    transcrire.py lancer <cours> [--appareil cpu|cuda]               cours entier, ou suite d'un cours coupé

Options : --langue fr (détectée sinon), --mots "terme, nom propre, ...", --modele (sinon, selon le mode du cours)
Chaque passage est écrit dans travail/segments.jsonl dès qu'il est prêt.
"""

import argparse
import json
import os
import platform
import time
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from environnement import carte_nvidia

from commun import MAISON, ecrire, ecrire_json, erreur, hms, lire_json, lire_jsonl

HZ = 16000
MODELES = {"rapide": "large-v3-turbo", "complet": "large-v3"}  # « mode » de travail/infos.json


def point_de_reprise(passages):
    return passages[-1]["fin"] if passages else 0.0


def fin_de_phrase(mots, suivant):
    """Vrai s'il faut couper avant `suivant` : silence, fin de phrase, ou passage déjà long."""
    duree, signe = mots[-1].end - mots[0].start, mots[-1].word.strip()[-1:]
    return (
        suivant.start - mots[-1].end > 1.5
        or (signe in ".?!…" and duree > 4)
        or (signe in ",;:" and duree > 15)
        or duree > 25
    )


def reunir(mots):
    return SimpleNamespace(start=mots[0].start, end=mots[-1].end, text="".join(m.word for m in mots))


def en_phrases(segments):
    """Coupe les passages de 30 s aux fins de phrase et aux silences, d'après l'heure de chaque mot."""
    for segment in segments:
        if not segment.words:
            yield segment
            continue
        mots = []
        for mot in segment.words:
            if mots and fin_de_phrase(mots, mot):
                yield reunir(mots)
                mots = []
            mots.append(mot)
        yield reunir(mots)


def ecrire_au_fil(chemin, passages, decalage, suivi=None):
    """Ajoute les passages un par un, chacun écrit sur le disque avant le suivant."""
    n = 0
    with open(chemin, "a", encoding="utf-8", newline="\n") as f:
        for p in passages:
            texte = p.text.strip()
            if not texte:
                continue
            debut, fin = (round(float(x) + decalage, 2) for x in (p.start, p.end))
            ligne = {"debut": debut, "fin": fin, "texte": texte}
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


def modele_du_mode(dossier):
    mode = lire_json(Path(dossier) / "travail" / "infos.json", {}).get("mode") or "rapide"
    if mode not in MODELES:
        erreur(f"mode « {mode} » inconnu : {' ou '.join(MODELES)}.")
    return MODELES[mode]


def charger_modele(nom, appareil, reglages):
    if appareil == "cuda":
        charger_nvidia()
    from faster_whisper import BatchedInferencePipeline, WhisperModel

    calcul = "int8_float16" if appareil == "cuda" else "int8"
    coeurs = reglages.get("coeurs") or os.cpu_count() or 4
    return BatchedInferencePipeline(WhisperModel(nom, device=appareil, compute_type=calcul, cpu_threads=coeurs))


def options(etat, reglages):
    return {
        "language": etat.get("langue"),
        "batch_size": reglages.get("lots", 4),
        "hotwords": etat.get("mots_donnes") or None,
        # Heure de chaque mot plutôt que « without_timestamps=False », qui perdait 6 % des mots à l'essai.
        "word_timestamps": True,
    }


def materiel(appareil):
    """Nom de la carte graphique ou du processeur, pour la fiche technique."""
    if appareil == "cuda":
        return f"carte graphique {carte_nvidia() or ''}".strip()
    nom = platform.processor() or platform.machine()
    if os.name == "nt":
        import winreg

        cle = r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, cle) as k:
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
        etat.update(
            etat="en cours",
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


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["tester", "lancer"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("--appareil", choices=["cpu", "cuda"])
    analyseur.add_argument("--modele")
    analyseur.add_argument("--langue")
    analyseur.add_argument("--mots")
    analyseur.add_argument("--debut", type=float)
    args = analyseur.parse_args()

    reglages = lire_json(MAISON / "reglages.json", {})
    # Une reprise garde les choix du premier lancement.
    etat = lire_json(Path(args.dossier) / "travail" / "transcription.json", {})
    etat["modele"] = etat.get("modele") or args.modele or modele_du_mode(args.dossier)
    etat["langue"] = etat.get("langue") or args.langue
    etat["mots_donnes"] = args.mots or etat.get("mots_donnes")
    appareil = args.appareil or reglages.get("appareil") or "cpu"
    if args.action == "tester":
        tester(args.dossier, etat, appareil, reglages, args.debut)
    else:
        lancer(args.dossier, etat, appareil, reglages)


if __name__ == "__main__":
    main()
