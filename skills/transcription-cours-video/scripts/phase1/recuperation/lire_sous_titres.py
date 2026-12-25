"""Importer des sous-titres existants (VTT, SRT, YouTube) : la transcription les prendra tels quels."""

import html
import json
import re
import tempfile
from pathlib import Path

from dossier_du_cours.avancement_du_cours import transcription_commencee
from dossier_du_cours.chemins_du_cours import chemins_du_cours
from phase1.recuperation.acces_youtube import est_youtube, youtube
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire
from sources_du_cours.garder_fichier_origine import garder_original


def secondes(horodatage):
    total = 0.0
    for x in horodatage.replace(",", ".").split(":"):
        total = total * 60 + float(x)
    return total


def lire_sous_titres(texte):
    """VTT ou SRT vers des passages {debut, fin, texte}."""
    passages = []
    for bloc in re.split(r"\n\s*\n", texte.replace("\r\n", "\n")):
        m = re.search(r"([\d:.,]+)\s*-->\s*([\d:.,]+)[^\n]*\n(.*)", bloc, re.S)
        if not m:
            continue
        contenu = html.unescape(" ".join(re.sub(r"<[^>]+>", "", m[3]).split()))
        if contenu and not (passages and passages[-1]["texte"] == contenu):
            passages.append({"debut": secondes(m[1]), "fin": secondes(m[2]), "texte": contenu})
    return passages


def sous_titres_youtube(url, langue, tmp):
    """Rend (fichier reçu, origine). Le format json3 évite les lignes répétées des sous-titres automatiques."""
    ydl = youtube(
        skip_download=True,
        writesubtitles=True,
        writeautomaticsub=True,
        noplaylist=True,
        subtitleslangs=[langue],
        subtitlesformat="json3",
        outtmpl=f"{tmp}/st.%(ext)s",
    )
    infos = ydl.extract_info(url, download=True)
    fichiers = list(Path(tmp).glob("*.json3"))
    if not fichiers:
        erreur(f"pas de sous-titres « {langue} » pour cette vidéo.")
    par_l_auteur = langue in (infos.get("subtitles") or {})
    return fichiers[0], "fournis par l'auteur" if par_l_auteur else "automatiques de YouTube"


def lire_json3(evenements):
    passages = []
    for e in evenements:
        contenu = " ".join("".join(s.get("utf8", "") for s in e.get("segs", [])).split())
        if contenu:
            t = e["tStartMs"] / 1000
            passages.append({"debut": t, "fin": t + e.get("dDurationMs", 0) / 1000, "texte": contenu})
    return passages


def importer_sous_titres(dossier, source, langue):
    """Rend (nombre de passages, origine). La première ligne écrite dit la langue et l'origine, les autres le texte."""
    chemins = chemins_du_cours(dossier)
    if transcription_commencee(dossier) or chemins.sous_titres.exists():
        erreur("une transcription ou des sous-titres existent déjà dans ce dossier.")
    with tempfile.TemporaryDirectory() as tmp:
        if est_youtube(source):
            recu, origine = sous_titres_youtube(source, langue, tmp)
            passages = lire_json3(json.loads(recu.read_text(encoding="utf-8"))["events"])
        else:
            recu, origine = Path(source), "fournis avec la vidéo"
            passages = lire_sous_titres(recu.read_text(encoding="utf-8-sig"))
        if not passages:
            erreur("aucun passage lisible dans ces sous-titres.")
        garder_original(recu, chemins.sources, f"sous-titres-origine{recu.suffix}")
    lignes = [{"langue": langue, "origine": origine}, *passages]
    ecrire(chemins.sous_titres, "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes))
    return len(passages), origine
