"""Lire et écrire les fichiers : JSON, JSON par lignes, texte et copies posés en entier ou pas du tout."""

import json
import os
import shutil
import time
from pathlib import Path


def lire_json(chemin, defaut=None):
    chemin = Path(chemin)
    if not chemin.exists():
        return defaut
    return json.loads(chemin.read_text(encoding="utf-8-sig"))


def nom_provisoire(chemin):
    """Coupé : le nom d'un export peut être aussi long que Windows le permet."""
    return chemin.with_name(chemin.name[:200] + ".tmp")


def provisoire_de(chemin):
    """Où écrire avant de renommer. Un reste est retiré, jamais rouvert : ce peut être un lien vers l'audio."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    provisoire = nom_provisoire(chemin)
    provisoire.unlink(missing_ok=True)
    return provisoire


def renommer(provisoire, chemin):
    for essai in range(5):
        try:
            provisoire.replace(chemin)
            return
        except PermissionError:  # antivirus ou aperçu qui tient le fichier un instant (Windows)
            if essai == 4:
                raise
            time.sleep(0.3)


def ecrire(chemin, texte):
    """Écrit en entier ou pas du tout : une coupure ne laisse pas de fichier tronqué."""
    provisoire = provisoire_de(chemin := Path(chemin))
    with open(provisoire, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
        f.flush()
        os.fsync(f.fileno())  # sinon une coupure de courant peut laisser le nom, sans le texte
    renommer(provisoire, chemin)


def copier(source, chemin):
    """Remplace l'ancien fichier sans jamais l'ouvrir : ce peut être un lien vers l'audio."""
    provisoire = provisoire_de(chemin := Path(chemin))
    shutil.copyfile(source, provisoire)
    renommer(provisoire, chemin)


def lier(source, chemin):
    """Pose un lien physique : le même fichier sous un autre nom. Faux si le disque ne sait pas le faire."""
    chemin = Path(chemin)
    if chemin.exists() and chemin.samefile(source):
        return True
    provisoire = provisoire_de(chemin)
    try:
        os.link(source, provisoire)
    except OSError:
        return False
    renommer(provisoire, chemin)
    return True


def ecrire_json(chemin, donnees):
    ecrire(chemin, json.dumps(donnees, ensure_ascii=False, indent=2) + "\n")


def lire_jsonl(chemin):
    """Lignes valides ; une dernière ligne coupée par un arrêt brutal est ignorée."""
    chemin = Path(chemin)
    if not chemin.exists():
        return []
    lignes = [x for x in chemin.read_text(encoding="utf-8-sig").split("\n") if x.strip()]
    donnees = []
    for i, ligne in enumerate(lignes):
        try:
            donnees.append(json.loads(ligne))
        except json.JSONDecodeError:
            if i < len(lignes) - 1:
                raise ValueError(f"{chemin}, ligne {i + 1} : JSON invalide") from None
    return donnees
