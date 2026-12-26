"""Écrire chaque passage dès qu'il est prêt, et reprendre après une coupure."""

import json
import os
from pathlib import Path

from phase2a.transcription.recouper_en_phrases import heures_des_mots
from socle.fichiers_de_donnees import ecrire, lire_jsonl


def point_de_reprise(passages):
    return passages[-1]["fin"] if passages else 0.0


def ecrire_au_fil(chemin, passages, decalage, suivi=None):
    """Ajoute les passages un par un, chacun écrit sur le disque avant le suivant."""
    n = 0
    with open(chemin, "a", encoding="utf-8", newline="\n") as f:
        for p in passages:
            texte = p.text.strip()
            if not texte:
                continue
            debut, fin = (round(float(x) + decalage, 2) for x in (p.start, p.end))
            ligne = {"debut": debut, "fin": fin, "texte": texte}
            # Sans elles, l'heure d'un paragraphe se calcule d'après les lettres, moins juste.
            if heures := heures_des_mots(p, decalage):
                ligne["mots"] = heures
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
            n += 1
            if suivi:
                suivi(ligne)
    return n


def reparer(chemin):
    """Retire une dernière ligne coupée en plein milieu, sinon la suite s'y collerait."""
    passages = lire_jsonl(chemin)
    if passages:
        ecrire(chemin, "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in passages))
    elif Path(chemin).exists():
        Path(chemin).unlink()
    return passages
