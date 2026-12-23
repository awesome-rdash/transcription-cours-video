"""Ce que les scripts partagent : dossiers, JSON, horodatages, carte graphique."""

import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

for flux in (sys.stdin, sys.stdout, sys.stderr):
    if hasattr(flux, "reconfigure"):
        flux.reconfigure(encoding="utf-8")

SKILL = Path(__file__).resolve().parent.parent
# La variable sert aux tests : ils ne touchent jamais le vrai dossier de l'utilisateur.
MAISON = Path(os.environ.get("TRANSCRIPTION_COURS_MAISON") or Path.home() / ".transcription-cours-video")
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def lire_json(chemin, defaut=None):
    chemin = Path(chemin)
    if not chemin.exists():
        return defaut
    return json.loads(chemin.read_text(encoding="utf-8-sig"))


def ecrire(chemin, texte):
    """Écrit en entier ou pas du tout : une coupure ne laisse pas de fichier tronqué."""
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    provisoire = chemin.with_name(chemin.name + ".tmp")
    provisoire.write_text(texte, encoding="utf-8", newline="\n")
    for essai in range(5):
        try:
            provisoire.replace(chemin)
            return
        except PermissionError:  # antivirus ou aperçu qui tient le fichier un instant (Windows)
            if essai == 4:
                raise
            time.sleep(0.3)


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


def hms(secondes, separateur=":"):
    """35:10, ou 1:02:03 après une heure. Avec un autre séparateur : 00-35-10."""
    s = int(secondes)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    if separateur != ":":
        return separateur.join(f"{x:02d}" for x in (h, m, s))
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def date_fr(valeur):
    """2026-12-22 ou 2026-12-22T23:40+01:00 ; tout autre texte est rendu tel quel."""
    try:
        d = datetime.fromisoformat(valeur)
    except (TypeError, ValueError):
        return valeur
    jour = f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"
    return jour if len(valeur) == 10 else f"{jour} à {d.hour} h {d.minute:02d}"


def slug(texte, longueur=50):
    """Nom de fichier sûr partout : ASCII, minuscules, tirets."""
    ascii_ = unicodedata.normalize("NFKD", texte or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")[:longueur].strip("-")


def carte_nvidia():
    if not shutil.which("nvidia-smi"):
        return None
    commande = ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]
    return subprocess.run(commande, capture_output=True, text=True).stdout.strip() or None


def erreur(message):
    sys.exit(f"ERREUR : {message}")


def refuser_ecoute_en_attente(travail):
    """Ce que la personne a écrit dans la page d'écoute ne doit pas manquer dans la version finale."""
    etat = lire_json(Path(travail) / "ecoute.json", {})
    if etat.get("blocs") or etat.get("reponses"):
        erreur("des corrections de la page d'écoute ne sont pas reportées : « 6-ecouter-et-corriger.py reprendre ».")


def refuser_sans_relecture(infos):
    """La relecture complète est toujours due ; si elle n'a pas pu se faire, le document doit le dire."""
    if not infos.get("relecture_modele"):
        erreur(
            "relecture complète par Opus pas notée (étape 5a). Une fois faite, remplir « relecture_modele » avec "
            "« 0-suivre-cours.py completer ». Opus indisponible : y écrire « aucune »."
        )


def fiche_du_cours(dossier):
    fiche = Path(dossier) / "travail" / "infos.json"
    if not fiche.exists():
        erreur(f"{dossier} n'est pas un dossier de cours.")
    return fiche
