"""Copier hors du cours ses .json, .jsonl et .md avant de le migrer. Jamais deux fois au même endroit.

<dossier durable>/migrations/<date et heure>/etats-avant.json      l'état de chaque cours du registre, avant
<dossier durable>/migrations/<date et heure>/<n>-<cours>/avant/    ses petits fichiers, avec leur chemin
"""

import os
import shutil
from datetime import datetime
from pathlib import Path

from dossier_du_cours.journal_de_migration import memes
from socle.chemins_du_skill import MAISON
from socle.fichiers_de_donnees import ecrire_json
from socle.nom_de_fichier_sur import slug

ETATS = "etats-avant.json"


def ouvrir_sauvegarde(etats):
    """Un dossier neuf à chaque « appliquer »."""
    base = MAISON / "migrations" / datetime.now().strftime("%Y-%m-%d-%Hh%M")
    dossier, n = base, 2
    while dossier.exists():
        dossier, n = base.with_name(f"{base.name}-{n}"), n + 1
    dossier.mkdir(parents=True)
    ecrire_json(dossier / ETATS, etats)
    return dossier


def sauvegarder(dossier, inventaire, ou):
    """Rend le dossier de ce cours dans la sauvegarde. Relit chaque copie : c'est elle que « annuler » remettra."""
    n = 1 + sum(1 for _ in ou.iterdir())
    ici = ou / f"{n:03}-{slug(Path(dossier).name, 40)}"
    ici.mkdir()  # déjà là : s'arrêter, ne rien écraser
    for chemin in inventaire:
        if chemin.endswith((".json", ".jsonl", ".md")):
            source, copie = Path(dossier) / chemin, ici / "avant" / chemin
            copie.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, copie)
            with open(copie, "rb+") as f:
                os.fsync(f.fileno())
            if not memes(source, copie):
                raise OSError(f"sauvegarde différente de l'original : {copie}")
    return ici
