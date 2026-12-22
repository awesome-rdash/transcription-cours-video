"""Dossiers de cours, registre des cours déjà faits, nettoyage.

    recuperer.py lister <url|dossier> | cours.py lister     tableau ✅ 🟠 🔴
    cours.py creer <dossier d'enregistrement>  < infos.json crée le dossier du cours
    cours.py completer <cours>                 < infos.json ajoute ou corrige des informations
    cours.py nettoyer <cours>                               supprime l'audio et la vidéo
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from commun import MAISON, ecrire_json, erreur, hms, lire_json, slug

REGISTRE = MAISON / "registre.json"
FICHIERS = ["transcription-brute.md", "texte-redige.md", "resume.md", "corrections.md"]
# Repris d'un cours à l'autre depuis reglages.json, pour ne pas les redemander.
REPRIS = ["realise_par", "organisme", "logo", "diplome", "annee_etude", "annee_universitaire", "semestre"]


def identifiant(video):
    """Stable d'une fois à l'autre : identifiant de la plateforme, sinon empreinte."""
    if video.get("id"):
        return video["id"]
    lien = video.get("lien") or ""
    if m := re.search(r"/Panopto/.*?[?&#]id=([0-9a-fA-F-]{36})", lien):
        return "panopto:" + m[1].lower()
    if m := re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|live/|shorts/|embed/))([\w-]{11})", lien):
        return "youtube:" + m[1]
    if video.get("fichier") and Path(video["fichier"]).is_file():
        chemin = Path(video["fichier"])
        with open(chemin, "rb") as f:
            return "fichier:" + hashlib.sha256(f.read(1 << 20) + str(chemin.stat().st_size).encode()).hexdigest()[:16]
    if lien:
        return "lien:" + hashlib.sha256(lien.encode()).hexdigest()[:16]
    raise ValueError(f"ni id, ni lien, ni fichier : {video.get('titre')}")


def statut(ident, registre):
    """Lu sur le disque : fait seulement si tous les fichiers voulus sont encore là."""
    dossier = registre.get(ident, {}).get("dossier")
    infos = lire_json(Path(dossier) / "travail" / "infos.json", {}) if dossier else {}
    voulus = FICHIERS + (["document.pdf"] if infos.get("pdf") else [])
    if dossier and all((Path(dossier) / f).exists() for f in voulus):
        return "✅"
    if dossier and (Path(dossier) / "travail" / "infos.json").exists():
        return "🟠"
    return "🔴"


def tableau(videos, registre):
    lignes = ["| | N° | Titre | Date | Durée |", "|---|---|---|---|---|"]
    for n, v in enumerate(videos, 1):
        titre = (v.get("titre") or "sans titre").replace("|", "\\|").replace("[", "(").replace("]", ")")
        titre = f"[{titre}]({v['lien']})" if v.get("lien") else titre
        duree = hms(v["duree"]) if v.get("duree") else "?"
        lignes.append(f"| {statut(identifiant(v), registre)} | {n} | {titre} | {v.get('date') or '?'} | {duree} |")
    total = sum(v.get("duree") or 0 for v in videos)
    lignes += ["", f"{len(videos)} vidéo(s), {hms(total)} au total. ✅ fait · 🟠 commencé · 🔴 pas encore fait"]
    return "\n".join(lignes)


def creer(racine, infos):
    if not infos.get("titre"):
        erreur("il manque au moins « titre » dans les informations.")
    reglages = lire_json(MAISON / "reglages.json", {})
    infos = {**{k: reglages[k] for k in REPRIS if reglages.get(k)}, **infos}
    infos["id"] = identifiant(infos)
    registre = lire_json(REGISTRE, {})
    if statut(infos["id"], registre) != "🔴":
        return Path(registre[infos["id"]]["dossier"]), False
    infos.setdefault("date_acces", datetime.now().astimezone().isoformat(timespec="minutes"))
    base = Path(racine).expanduser().resolve() / (slug(infos["titre"], 80) or "cours")
    dossier, n = base, 2
    while dossier.exists():
        dossier, n = base.with_name(f"{base.name}-{n}"), n + 1
    (dossier / "images").mkdir(parents=True)
    ecrire_json(dossier / "travail" / "infos.json", infos)
    registre[infos["id"]] = {"titre": infos["titre"], "lien": infos.get("lien"), "dossier": str(dossier), "date": infos["date_acces"]}
    ecrire_json(REGISTRE, registre)
    return dossier, True


def nettoyer(dossier):
    """Ne touche qu'aux médias que le skill a lui-même mis dans travail/."""
    retires = [f for motif in ("audio.*", "video.*", "video-*.*") for f in (Path(dossier) / "travail").glob(motif)]
    for f in retires:
        f.unlink()
    return [f.name for f in retires]


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("action", choices=["lister", "creer", "completer", "nettoyer"])
    a.add_argument("dossier", nargs="?")
    a = a.parse_args()
    if a.action != "lister" and not a.dossier:
        erreur("indiquer le dossier.")
    if a.action == "nettoyer":
        print("Supprimés :", ", ".join(nettoyer(a.dossier)) or "rien")
        sys.exit()
    try:
        recu = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        erreur(f"JSON attendu sur l'entrée standard ({e}).")
    if a.action == "lister":
        print(tableau(recu, lire_json(REGISTRE, {})))
    elif a.action == "creer":
        dossier, nouveau = creer(a.dossier, recu)
        print(f"{'Créé' if nouveau else 'Déjà commencé ou fait, dossier repris'} : {dossier}")
    else:
        chemin = Path(a.dossier) / "travail" / "infos.json"
        if not chemin.exists():
            erreur(f"{a.dossier} n'est pas un dossier de cours.")
        ecrire_json(chemin, {**lire_json(chemin), **recu})
        print("Informations mises à jour.")
