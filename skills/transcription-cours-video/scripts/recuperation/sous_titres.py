"""Importer des sous-titres existants (VTT, SRT, YouTube) à la place d'une transcription."""

import html
import json
import re
import tempfile
from datetime import datetime
from pathlib import Path

from cours.fiche_technique import ecrire_fiche
from recuperation.youtube import est_youtube, youtube
from socle.console import erreur
from socle.fichiers import ecrire, ecrire_json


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


def sous_titres_youtube(url, langue):
    """Le format json3 évite les lignes répétées des sous-titres automatiques."""
    with tempfile.TemporaryDirectory() as tmp:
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
        evenements = json.loads(fichiers[0].read_text(encoding="utf-8"))["events"]
    passages = []
    for e in evenements:
        contenu = " ".join("".join(s.get("utf8", "") for s in e.get("segs", [])).split())
        if contenu:
            t = e["tStartMs"] / 1000
            passages.append({"debut": t, "fin": t + e.get("dDurationMs", 0) / 1000, "texte": contenu})
    par_l_auteur = langue in (infos.get("subtitles") or {})
    return passages, "fournis par l'auteur" if par_l_auteur else "automatiques de YouTube"


def importer_sous_titres(dossier, source, langue):
    """Met des sous-titres à la place d'une transcription. Rend (nombre de passages, origine)."""
    travail = Path(dossier) / "travail"
    if (travail / "segments.jsonl").exists():
        erreur("une transcription existe déjà dans ce dossier.")
    if est_youtube(source):
        passages, origine = sous_titres_youtube(source, langue)
    else:
        passages, origine = lire_sous_titres(Path(source).read_text(encoding="utf-8-sig")), "fournis avec la vidéo"
    if not passages:
        erreur("aucun passage lisible dans ces sous-titres.")
    ecrire(travail / "segments.jsonl", "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in passages))
    ecrire_json(
        travail / "transcription.json",
        {
            "etat": "fini",
            "modele": f"sous-titres {origine}",
            "langue": langue,
            "duree_audio": passages[-1]["fin"],
            "date": datetime.now().astimezone().isoformat(timespec="minutes"),
            "mots": sum(len(p["texte"].split()) for p in passages),
        },
    )
    ecrire_fiche(dossier)
    return len(passages), origine
