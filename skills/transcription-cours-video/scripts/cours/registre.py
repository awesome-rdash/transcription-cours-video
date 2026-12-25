"""Registre des cours déjà faits : reconnaître une vidéo et dire où elle en est."""

import hashlib
import re
from pathlib import Path

from socle.chemins import MAISON
from socle.fichiers import lire_json
from socle.temps import hms

REGISTRE = MAISON / "registre.json"


FICHIERS = ["transcription-brute.md", "texte-redige.md", "resume.md", "corrections.md"]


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


def informations(ident, registre):
    dossier = registre.get(ident, {}).get("dossier")
    return lire_json(Path(dossier) / "travail" / "infos.json", {}) if dossier else {}


def cours_tires(infos, registre):
    """{identifiant: état} des cours faits d'extraits de cette vidéo, sans ceux dont le dossier a disparu."""
    etats = {i: statut(i, registre) for i in infos.get("repartie_dans") or []}
    return {i: etat for i, etat in etats.items() if etat != "🔴"}


def statut(ident, registre):
    """Lu sur le disque : fait seulement si tous les fichiers voulus sont encore là.

    Une vidéo répartie n'est faite que quand tous les cours qui en sont tirés le sont.
    """
    dossier, infos = registre.get(ident, {}).get("dossier"), informations(ident, registre)
    if tires := cours_tires(infos, registre):
        return "✅" if set(tires.values()) == {"✅"} else "🟠"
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
        if tires := cours_tires(informations(identifiant(v), registre), registre):
            titre += " → cours réels : " + ", ".join(registre[i]["titre"].replace("|", "\\|") for i in tires)
        duree = hms(v["duree"]) if v.get("duree") else "?"
        etat = statut(identifiant(v), registre)
        lignes.append(f"| {etat} | {n} | {titre} | {v.get('date') or '?'} | {duree} |")
    total = hms(sum(v.get("duree") or 0 for v in videos))
    lignes += ["", f"{len(videos)} vidéo(s), {total} au total. ✅ fait · 🟠 commencé · 🔴 pas encore fait"]
    return "\n".join(lignes)
