"""regles/<profil>/, choisi par le champ « profil » de la fiche d'un cours."""

from socle.chemins_du_skill import SKILL
from socle.console_du_script import erreur


def dossier_des_regles(infos):
    regles, nom = SKILL / "regles", infos.get("profil") or "cours-ifsi"
    connus = sorted(d.name for d in regles.iterdir() if d.is_dir())
    if nom not in connus:
        erreur(f"profil de règles inconnu : « {nom} ». Profils possibles : {', '.join(connus)}.")
    return regles / nom
