"""Vérifie ou installe l'environnement Python durable. Bibliothèque standard seulement.

python environnement.py verifier
python environnement.py installer [--nvidia]
"""

import argparse
import json
import os
import shutil
import subprocess
import sys

from commun import MAISON, SKILL, erreur

VENV = MAISON / "venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
NVIDIA = ["nvidia-cublas-cu12", "nvidia-cudnn-cu12==9.*"]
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


def carte_nvidia():
    if not shutil.which("nvidia-smi"):
        return None
    commande = ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]
    return subprocess.run(commande, capture_output=True, text=True).stdout.strip() or None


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


def installer(nvidia):
    if sys.version_info < (3, 10):
        erreur("Python 3.10 ou plus récent est nécessaire.")
    if not PYTHON.exists():
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    pip = [str(PYTHON), "-m", "pip", "install", "--disable-pip-version-check", "-q"]
    subprocess.run([*pip, "-r", str(SKILL / "scripts" / "requirements.txt")], check=True)
    if nvidia:
        subprocess.run([*pip, *NVIDIA], check=True)


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["verifier", "installer"])
    analyseur.add_argument("--nvidia", action="store_true", help="ajoute les bibliothèques de calcul NVIDIA")
    args = analyseur.parse_args()

    if args.action == "installer":
        installer(args.nvidia)
    resultat = etat()
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    sys.exit(0 if resultat["pret"] else 1)


if __name__ == "__main__":
    main()
