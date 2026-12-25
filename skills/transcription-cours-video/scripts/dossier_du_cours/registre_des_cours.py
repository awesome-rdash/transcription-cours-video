"""Registre des cours déjà faits : reconnaître une vidéo et dire où elle en est."""

import hashlib
import re
from pathlib import Path

from dossier_du_cours.chemins_du_cours import Chemins, chemins_du_cours
from socle.chemins_du_skill import MAISON
from socle.fichiers_de_donnees import lire_json
from socle.horodatages_affiches import hms

REGISTRE = MAISON / "registre.json"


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
    return lire_json(chemins_du_cours(dossier).fiche, {}) if dossier else {}


def cours_tires(infos, registre, lire=informations):
    """{identifiant: état} des cours faits d'extraits de cette vidéo, sans ceux dont le dossier a disparu."""
    etats = {i: statut(i, registre, lire) for i in infos.get("repartie_dans") or []}
    return {i: etat for i, etat in etats.items() if etat != "🔴"}


def statut(ident, registre, lire=informations):
    """Lu sur le disque : fait quand son pivot est écrit, quels que soient les exports voulus.

    Une vidéo répartie n'est faite que quand tous les cours qui en sont tirés le sont.
    `lire` : pour la migration, qui compare l'état d'un cours avant et après.
    """
    infos = lire(ident, registre)
    if tires := cours_tires(infos, registre, lire):
        return "✅" if set(tires.values()) == {"✅"} else "🟠"
    if not infos:
        return "🔴"
    return "✅" if Chemins(registre[ident]["dossier"]).pivot.exists() else "🟠"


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
