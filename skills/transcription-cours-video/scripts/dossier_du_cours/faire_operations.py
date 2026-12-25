"""Les opérations de la migration sur un cours. Chacune se refait sans dommage, et se défait.

{"op": "creer", "ou"} · {"op": "deplacer", "de", "vers"} · {"op": "ecrire", "ou", "texte"}
{"op": "lier", "source", "ou"} · {"op": "retirer", "ou"}, dont une copie est dans la sauvegarde
"""

import os
import shutil
import time
from pathlib import Path

from dossier_du_cours.journal_de_migration import garde, memes
from socle.fichiers_de_donnees import copier, ecrire, lier, nom_provisoire, provisoire_de, renommer


class Refus(Exception):
    """Ce que la migration a trouvé n'est pas ce qu'elle attendait : elle s'arrête là pour ce cours."""


def deplacer(source, cible):
    """Un seul geste, qui n'écrase jamais. Déjà fait : rien à faire."""
    if not os.path.lexists(source):
        if os.path.lexists(cible):
            return
        raise Refus(f"introuvable : {source}")
    if os.path.lexists(cible):
        raise Refus(f"existe déjà : {cible}")
    for essai in range(5):
        try:
            os.rename(source, cible)
            return
        except PermissionError:  # antivirus ou aperçu qui tient le fichier un instant (Windows)
            if essai == 4:
                raise
            time.sleep(0.3)


def retirer(fichier, copie):
    """Seulement si la sauvegarde a le même contenu."""
    nom_provisoire(fichier).unlink(missing_ok=True)  # resté d'une annulation coupée
    if fichier.exists():
        if not copie.exists() or not memes(fichier, copie):
            raise Refus(f"changé depuis la sauvegarde : {fichier}")
        fichier.unlink()


def remettre(copie, fichier):
    """Avec sa date. En entier, ou pas du tout."""
    nom_provisoire(fichier).unlink(missing_ok=True)  # resté d'une coupure
    if not (fichier.exists() and memes(copie, fichier) and copie.stat().st_mtime_ns == fichier.stat().st_mtime_ns):
        provisoire = provisoire_de(fichier)
        shutil.copy2(copie, provisoire)
        renommer(provisoire, fichier)


def poser_lien(source, ou):
    """Rend ce qu'il faut signaler, ou None. Un support manquant n'empêche pas de migrer le cours."""
    try:
        if not ou.exists() and not lier(source, ou):
            copier(source, ou)
    except OSError as e:
        return f"support pas gardé, {ou.name} : {e.strerror or e}"


def faire(dossier, journal, op):
    """Rend ce qu'il faut signaler, ou None."""
    ou = Path(dossier) / op.get("ou", "")
    if op["op"] == "creer":
        ou.mkdir(exist_ok=True)
    elif op["op"] == "deplacer":
        deplacer(Path(dossier) / op["de"], Path(dossier) / op["vers"])
    elif op["op"] == "ecrire":
        if ou.exists() and ou.read_bytes() != op["texte"].encode():
            raise Refus(f"existe déjà : {ou}")
        ecrire(ou, op["texte"])
    elif op["op"] == "lier":
        return poser_lien(op["source"], ou)
    else:
        retirer(ou, garde(journal, op["ou"]))


def defaire(dossier, journal, op):
    """Rend ce qu'il faut signaler, ou None. Suppose que les fichiers changés depuis ont été mis à l'abri."""
    ou = Path(dossier) / op.get("ou", "")
    if op["op"] in ("ecrire", "lier"):
        nom_provisoire(ou).unlink(missing_ok=True)  # resté d'une coupure
    if op["op"] == "creer":
        if ou.is_dir() and any(ou.iterdir()):
            return f"laissé, il n'est pas vide : {ou}"
        if ou.is_dir():
            ou.rmdir()
    elif op["op"] == "deplacer":
        if os.path.lexists(Path(dossier) / op["vers"]):
            deplacer(Path(dossier) / op["vers"], Path(dossier) / op["de"])
    elif op["op"] == "ecrire":
        ou.unlink(missing_ok=True)
    elif op["op"] == "lier":
        if ou.exists():
            source = Path(op["source"])
            # Sans l'original, ou s'il a changé, c'est peut-être la dernière copie.
            if not source.exists() or not (ou.samefile(source) or memes(ou, source)):
                return f"laissé, ce n'est plus le même fichier que l'original : {ou}"
            ou.unlink()
    else:
        remettre(garde(journal, op["ou"]), ou)
