"""Installation de l'environnement Python du skill. Bibliothèque standard seulement."""

import subprocess
import sys

from phase0.etat_environnement import PYTHON, VENV
from socle.chemins_du_skill import SKILL
from socle.console_du_script import erreur

NVIDIA = ["nvidia-cublas-cu12", "nvidia-cudnn-cu12==9.*"]


def installer(nvidia):
    if sys.version_info < (3, 10):
        erreur("Python 3.10 ou plus récent est nécessaire.")
    if not PYTHON.exists():
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    pip = [str(PYTHON), "-m", "pip", "install", "--disable-pip-version-check", "-q"]
    subprocess.run([*pip, "-r", str(SKILL / "scripts" / "requirements.txt")], check=True)
    if nvidia:
        subprocess.run([*pip, *NVIDIA], check=True)
