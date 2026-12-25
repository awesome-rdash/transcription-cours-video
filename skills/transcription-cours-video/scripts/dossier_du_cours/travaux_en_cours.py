"""Les scripts du skill qui tournent sur cette machine : la migration ne déplace rien sous leurs pieds."""

import json
import os
import re
import subprocess

from socle.console_du_script import erreur

# Tous ceux qui durent, et la migration elle-même, sous leurs noms d'avant et d'après leur renommage.
SCRIPTS = re.compile(
    r"\b\d[abc]?-(transcrire-audio|reecouter-passages|ecouter-et-corriger|ecouter-cours|recuperer-video|"
    r"extraire-diapos|analyser-support|repartir-cours|migrer-cours)\.py"
)
WINDOWS = (
    "Get-CimInstance Win32_Process -Filter \"Name LIKE 'py%'\" | "
    "Select-Object ProcessId, CommandLine | ConvertTo-Json -Compress"
)


def processus_python():
    """[(numéro, commande)]"""
    if os.name == "nt":
        sortie = lancer(
            ["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + WINDOWS]
        )
        lus = json.loads(sortie or "[]")
        lus = lus if isinstance(lus, list) else [lus]
        return [(p["ProcessId"], p["CommandLine"] or "") for p in lus]
    lignes = (ligne.split(None, 1) for ligne in lancer(["ps", "-eo", "pid=,args="]).splitlines())
    return [(int(p), commande) for p, commande in lignes if "python" in commande.split()[0]]


def lancer(commande):
    return subprocess.run(commande, capture_output=True, check=True, timeout=60, encoding="utf-8").stdout


def refuser_travaux_en_cours():
    try:
        tous = processus_python()
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        erreur(f"impossible de voir si une transcription ou une page d'écoute est ouverte ({e}). Rien n'est fait.")
    # Le lanceur de l'environnement Python est notre parent, avec la même commande.
    nous = os.getpid(), os.getppid()
    autres = [(p, m[0]) for p, commande in tous if p not in nous and (m := SCRIPTS.search(commande))]
    if autres:
        liste = ", ".join(f"{script} (processus {p})" for p, script in autres)
        erreur(f"le skill travaille en ce moment : {liste}. Attendre la fin, ou fermer la page d'écoute.")
