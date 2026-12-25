"""Le raccourci du Bureau qui ouvre la page d'accueil des écoutes, sans Claude."""

import os
import subprocess
import sys

from socle.chemins_du_skill import SKILL
from socle.console_du_script import erreur

NOM = "Écoute des cours.lnk"
AIDE = "Ouvre la liste des cours à écouter"
SCRIPT = SKILL / "scripts" / "2c-ecouter-cours.py"
# Les valeurs passent par l'environnement : ni guillemet ni accent d'un chemin ne peut casser la commande.
CREER = """
$dossier = if ($env:ECOUTE_DOSSIER) { $env:ECOUTE_DOSSIER } else { [Environment]::GetFolderPath('Desktop') }
$chemin = Join-Path $dossier $env:ECOUTE_NOM
$lien = (New-Object -ComObject WScript.Shell).CreateShortcut($chemin)
$lien.TargetPath = $env:ECOUTE_PYTHON
$lien.Arguments = '"' + $env:ECOUTE_SCRIPT + '" accueil --navigateur'
$lien.WorkingDirectory = $env:USERPROFILE
$lien.WindowStyle = 7
$lien.Description = $env:ECOUTE_AIDE
$lien.Save()
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$chemin
"""


def poser(dossier=""):
    """Crée ou remplace le raccourci, sur le Bureau sauf `dossier`. Fenêtre réduite : la fermer arrête la page."""
    if os.name != "nt":
        erreur(f"raccourci prévu pour Windows seulement. Lancer : {sys.executable} {SCRIPT} accueil --navigateur")
    valeurs = {"DOSSIER": dossier, "NOM": NOM, "PYTHON": sys.executable, "SCRIPT": SCRIPT, "AIDE": AIDE}
    r = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", CREER],
        capture_output=True,
        env={**os.environ, **{f"ECOUTE_{k}": str(v) for k, v in valeurs.items()}},
    )
    if r.returncode or r.stderr:
        erreur(f"raccourci pas créé ({r.stderr.decode(errors='replace').strip()[:300]}).")
    print(f"Raccourci posé : {r.stdout.decode('utf-8', errors='replace').strip()}")
