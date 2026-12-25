"""Panopto : récupérer en une fois ce que copier_page_panopto.js a copié depuis la page."""

import json

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from phase1.recuperation.lire_presse_papiers import lire_presse_papiers
from phase1.recuperation.recuperer_piste import recuperer
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire_json
from sources_du_cours.recadrer_horodatages import recadrer, recadrer_segments


def recuperer_page(cours, debut, duree):
    """Tout ce que copier_page_panopto.js a mis dans le presse-papiers : audio, vidéos, leur calage, horodatages."""
    recu = json.loads(lire_presse_papiers("{"))
    extraits = []
    for video in recu.get("videos") or []:
        if extrait := recadrer_segments(video["segments"], debut, duree):
            extraits.append((video["url"], *extrait))
    adresses = [url for url in (recu.get("audio"), *(e[0] for e in extraits)) if url]
    if not adresses or not all(a.startswith("https://") for a in adresses):
        erreur("aucune adresse https:// reçue.")

    if recu.get("audio"):
        recuperer(cours, "audio", recu["audio"], debut, duree)
    videos = []
    for n, (url, depart, longueur, segments) in enumerate(extraits, 1):
        videos.append({"fichier": recuperer(cours, f"video-{n}", url, depart, longueur), "segments": segments})
    diapos = [{k: d.get(k) for k in ("t", "titre", "texte")} for d in recu.get("diapos") or []]
    diapos = recadrer(diapos, debut, duree)
    ecrire_json(chemins_du_cours(cours).horodatages, {"videos": videos, "diapos": diapos})
    avec_texte = sum(bool(d["texte"]) for d in diapos)
    print(f"horodatages.json : {len(diapos)} changements de diapo, dont {avec_texte} avec texte")
