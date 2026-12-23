"""Le modèle de reconnaissance vocale : choix, chargement, réglages, matériel qui le fait tourner."""

import os
import platform
from pathlib import Path

from socle.console import erreur
from socle.fichiers import lire_json
from socle.materiel import carte_nvidia

MODELES = ["large-v3-turbo", "large-v3"]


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


def modele_du_cours(dossier):
    modele = lire_json(Path(dossier) / "travail" / "infos.json", {}).get("modele") or MODELES[0]
    if modele not in MODELES:
        erreur(f"modèle « {modele} » inconnu : {' ou '.join(MODELES)}.")
    return modele


def modele_present(nom):
    from faster_whisper import download_model

    try:
        return bool(download_model(nom, local_files_only=True))
    except Exception:  # le type d'erreur dépend de la version de huggingface_hub
        return False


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
