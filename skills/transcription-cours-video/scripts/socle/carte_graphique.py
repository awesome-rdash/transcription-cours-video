"""Ce que la machine offre pour le calcul."""

import shutil
import subprocess


def carte_nvidia():
    if not shutil.which("nvidia-smi"):
        return None
    commande = ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]
    return subprocess.run(commande, capture_output=True, text=True).stdout.strip() or None
