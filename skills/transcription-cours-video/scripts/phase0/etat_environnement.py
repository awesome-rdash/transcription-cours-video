"""État de l'environnement Python du skill. Bibliothèque standard seulement."""

import json
import os
import shutil
import subprocess

from socle.carte_graphique import carte_nvidia
from socle.chemins_du_skill import MAISON

VENV = MAISON / "venv"


PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


SONDE = """
import importlib.metadata as m, json
def v(n):
    try: return m.version(n)
    except m.PackageNotFoundError: return None
print(json.dumps({n: v(n) for n in %r}))
"""


PAQUETS = [
    "faster-whisper",
    "av",
    "numpy",
    "pillow",
    "markdown",
    "pypdf",
    "pypdfium2",
    "cryptography",
    "yt-dlp",
    "nvidia-cublas-cu12",
    "nvidia-cudnn-cu12",
]


def etat():
    """Ce qui est installé, ce qui manque, et ce que la machine permet."""
    versions = {}
    if PYTHON.exists():
        sonde = subprocess.run([str(PYTHON), "-c", SONDE % PAQUETS], capture_output=True, text=True)
        versions = json.loads(sonde.stdout) if sonde.returncode == 0 else {}
    manquants = [p for p in PAQUETS if not p.startswith("nvidia") and not versions.get(p)]
    if (versions.get("av") or "0").split(".")[0] > "15":
        manquants.append("av<16")
    existant = next(p for p in [MAISON, *MAISON.parents] if p.exists())
    return {
        "pret": not manquants,
        "python": str(PYTHON),
        "manquants": manquants,
        "versions": {k: v for k, v in versions.items() if v},
        "carte_nvidia": carte_nvidia(),
        "bibliotheques_nvidia": bool(versions.get("nvidia-cublas-cu12") and versions.get("nvidia-cudnn-cu12")),
        "disque_libre_go": round(shutil.disk_usage(existant).free / 1e9, 1),
        "reglages": str(MAISON / "reglages.json"),
    }
