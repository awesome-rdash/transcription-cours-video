"""Liste les vidéos, récupère l'audio, la vidéo ou des sous-titres existants.

    recuperer.py lister <url YouTube|dossier|fichier>       JSON, à donner à cours.py lister
    recuperer.py audio  <cours> <source> [--debut S --duree S]
    recuperer.py video  <cours> <source> [--debut S --duree S]
    recuperer.py page   <cours> [--debut S --duree S]       tout d'un coup, depuis le presse-papiers :
                                                             {"audio": url, "videos": [{"url", "segments"}],
                                                              "diapos": [{"t", "titre", "texte"}]}
    recuperer.py sous-titres <cours> <fichier .vtt/.srt|url YouTube> [--langue fr]

<source> : un fichier, une adresse YouTube, « - » (adresse d'un flux lue sur l'entrée
standard) ou « presse-papiers » (adresse lue dans le presse-papiers, puis effacée).
L'adresse d'un flux peut s'ouvrir sans connexion : elle n'est ni écrite ni affichée.
"""
import argparse
import html
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from commun import ecrire, ecrire_json, erreur, lire_json

MEDIAS = {".mp4", ".mkv", ".webm", ".mov", ".avi", ".m4v", ".mp3", ".m4a", ".wav", ".ogg", ".opus", ".flac", ".aac", ".wma"}


def est_youtube(source):
    return bool(re.match(r"https?://([\w-]+\.)*(youtube\.com|youtu\.be)/", source))


def youtube(**options):
    import yt_dlp
    return yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "noprogress": True, **options})


def date_iso(aaaammjj):
    return f"{aaaammjj[:4]}-{aaaammjj[4:6]}-{aaaammjj[6:]}" if aaaammjj else None


def lister(source):
    if est_youtube(source):
        infos = youtube(extract_flat="in_playlist").extract_info(source, download=False)
        return [{
            "titre": v.get("title"), "date": date_iso(v.get("upload_date")), "duree": v.get("duration"),
            "lien": f"https://www.youtube.com/watch?v={v['id']}", "intervenant": v.get("channel") or v.get("uploader"),
        } for v in infos.get("entries") or [infos]]
    import av
    chemin = Path(source).expanduser()
    if not chemin.exists():
        erreur(f"introuvable : {source}")
    fichiers = [chemin] if chemin.is_file() else sorted(f for f in chemin.rglob("*") if f.suffix.lower() in MEDIAS)
    videos = []
    for f in fichiers:
        with av.open(str(f)) as c:
            duree = c.duration / 1e6 if c.duration else None
        date = datetime.fromtimestamp(f.stat().st_mtime).date().isoformat()
        videos.append({"titre": f.stem, "date": date, "duree": duree, "fichier": str(f.resolve())})
    return videos


def lire_presse_papiers(attendu):
    """Lit le presse-papiers et le vide, seulement si c'est bien le contenu attendu."""
    import tkinter
    racine = tkinter.Tk()
    racine.withdraw()
    try:
        contenu = racine.clipboard_get().strip()
        if not contenu.startswith(attendu):
            erreur("le presse-papiers ne contient pas ce qui était attendu : recliquer sur le bouton de la page.")
        racine.clipboard_clear()
        racine.clipboard_append(" ")
        racine.update()
        return contenu
    except tkinter.TclError:
        erreur("le presse-papiers est vide ou illisible.")
    finally:
        racine.destroy()


def recadrer(diapos, debut=0, duree=None):
    """Horodatages d'un extrait : la diapo déjà affichée au début est gardée, à 0."""
    diapos = sorted(diapos, key=lambda d: d["t"])
    avant = [d for d in diapos if d["t"] <= debut]
    dedans = avant[-1:] + [d for d in diapos if d["t"] > debut and (duree is None or d["t"] < debut + duree)]
    return [{**d, "t": round(max(d["t"] - debut, 0), 2)} for d in dedans]


def recadrer_segments(segments, debut=0, duree=None):
    """Un cours monté a une vidéo décalée par rapport à l'audio. Chaque segment dit
    [début dans le cours, début dans la vidéo, fin dans le cours].
    Rend (début et durée à prendre dans la vidéo, segments de l'extrait)."""
    limite = float("inf") if duree is None else debut + duree
    gardes = [[max(c, debut), v + max(debut - c, 0), min(f, limite)] for c, v, f in segments]
    gardes = [x for x in gardes if x[2] > x[0]]
    if not gardes:
        return None
    if not debut and duree is None:
        return 0, None, gardes
    v0 = max(min(v for _, v, _ in gardes) - 1, 0)
    v1 = max(v + f - c for c, v, f in gardes)
    return v0, v1 - v0, [[c - debut, v - v0, f - debut] for c, v, f in gardes]


def lire_adresse(source):
    if source == "-":
        adresse = sys.stdin.readline().strip()
    elif source == "presse-papiers":
        adresse = lire_presse_papiers("https://")
    else:
        return source
    if not adresse.startswith("https://"):
        erreur("aucune adresse https:// reçue.")
    return adresse


def copier(source, dossier, genre, debut=0, duree=None, nom=None):
    """Copie une piste sans la réencoder ; avec debut, l'extrait commence à 0."""
    import av
    options = {"reconnect": "1", "reconnect_streamed": "1"} if source.startswith("http") else {}
    with av.open(source, options=options) as entree:
        pistes = entree.streams.audio if genre == "audio" else [p for p in entree.streams.video if not p.disposition & av.stream.Disposition.attached_pic]
        if not pistes:
            erreur(f"cette source n'a pas de piste {genre}.")
        # La plus large : un flux HLS propose souvent plusieurs tailles.
        piste = max(pistes, key=lambda p: p.codec_context.width) if genre == "video" else pistes[0]
        extension = ".m4a" if piste.codec_context.name == "aac" else ".mka" if genre == "audio" else ".mkv"
        sortie = Path(dossier) / "travail" / ((nom or genre) + extension)
        partiel = sortie.with_name(f"partiel-{sortie.name}")
        origine = (entree.start_time or 0) / 1e6
        # Un saut dans un flux HLS peut tomber sur la fin du flux : lire depuis le début.
        if debut and "://" not in source:
            entree.seek(int((origine + debut) * 1e6))
        fin = 0
        with av.open(str(partiel), "w") as s:
            copie = s.add_stream_from_template(piste)
            commence = False
            for paquet in entree.demux(piste):
                if paquet.dts is None or paquet.pts is None:
                    continue
                t = float(paquet.pts * paquet.time_base) - origine - debut
                if not commence and (t < 0 or (genre == "video" and not paquet.is_keyframe)):
                    continue
                if duree and t >= duree:
                    break
                commence = True
                decalage = round((origine + debut) / paquet.time_base)
                paquet.pts, paquet.dts = paquet.pts - decalage, paquet.dts - decalage
                paquet.stream = copie
                s.mux(paquet)
                fin = max(fin, t)
        if not commence:
            partiel.unlink(missing_ok=True)
            erreur("rien à récupérer à cet endroit de la vidéo.")
        partiel.replace(sortie)
    return sortie, fin


def telecharger_youtube(source, dossier, genre):
    fmt = "bestaudio[ext=m4a]/bestaudio" if genre == "audio" else "bestvideo[height<=1080][ext=mp4]/bestvideo[height<=1080]"
    ydl = youtube(format=fmt, outtmpl=str(Path(dossier) / "travail" / f"{genre}.%(ext)s"), noplaylist=True)
    infos = ydl.extract_info(source, download=True)
    return Path(ydl.prepare_filename(infos)), infos.get("duration") or 0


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
        ydl = youtube(skip_download=True, writesubtitles=True, writeautomaticsub=True, noplaylist=True,
                      subtitleslangs=[langue], subtitlesformat="json3", outtmpl=f"{tmp}/st.%(ext)s")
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
    return passages, "fournis par l'auteur" if langue in (infos.get("subtitles") or {}) else "automatiques de YouTube"


def importer_sous_titres(dossier, source, langue):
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
    ecrire_json(travail / "transcription.json", {
        "etat": "fini", "modele": f"sous-titres {origine}", "langue": langue, "duree_audio": passages[-1]["fin"],
        "date": datetime.now().astimezone().isoformat(timespec="minutes"),
        "mots": sum(len(p["texte"].split()) for p in passages),
    })
    return len(passages), origine


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("action", choices=["lister", "audio", "video", "page", "sous-titres"])
    a.add_argument("cible")
    a.add_argument("source", nargs="?")
    a.add_argument("--debut", type=float, default=0)
    a.add_argument("--duree", type=float)
    a.add_argument("--langue", default="fr")
    a = a.parse_args()
    if a.action == "lister":
        print(json.dumps(lister(a.cible), ensure_ascii=False))
        sys.exit()
    if not (a.source or a.action == "page") or not (Path(a.cible) / "travail" / "infos.json").exists():
        erreur("indiquer un dossier créé par cours.py, puis la source.")
    if a.action == "sous-titres":
        n, origine = importer_sous_titres(a.cible, a.source, a.langue)
        print(f"{n} passages importés, sous-titres {origine}.")
        sys.exit()
    recu = {}
    if a.action == "page":
        recu = json.loads(lire_presse_papiers("{"))
        sources = [("audio", recu["audio"], a.debut, a.duree)] if recu.get("audio") else []
        videos = []
        for v in recu.get("videos") or []:
            if part := recadrer_segments(v["segments"], a.debut, a.duree):
                sources.append((f"video-{len(videos) + 1}", v["url"], *part[:2]))
                videos.append(part[2])
        if not sources or not all(x[1].startswith("https://") for x in sources):
            erreur("aucune adresse https:// reçue.")
    else:
        sources = [(a.action, lire_adresse(a.source), a.debut, a.duree)]
    fichiers = {}
    for nom, source, debut, duree in sources:
        genre = nom.split("-")[0]
        try:
            if est_youtube(source):
                if a.debut or a.duree:
                    erreur("pas d'extrait direct depuis YouTube : récupérer la vidéo, puis relancer sur le fichier.")
                fichier, fin = telecharger_youtube(source, a.cible, genre)
            else:
                if "://" not in source and not Path(source).is_file():
                    erreur(f"fichier introuvable : {source}")
                fichier, fin = copier(source, a.cible, genre, debut, duree, nom)
        except Exception as e:
            # Les erreurs réseau citent l'adresse du flux : ne pas la laisser passer.
            message = str(e).replace(source, "<adresse masquée>") if "://" in source else str(e)
            erreur(f"{nom}, {type(e).__name__} : " + re.sub(r"https?://\S+", "<adresse masquée>", message))
        fichiers[nom] = fichier.name
        if genre == "audio":
            infos = Path(a.cible) / "travail" / "infos.json"
            ecrire_json(infos, {**lire_json(infos), "duree": round(fin)})
        print(f"{fichier.name} : {fichier.stat().st_size / 1e6:.0f} Mo, {fin / 60:.1f} min")
    if recu:
        diapos = recadrer([{k: d.get(k) for k in ("t", "titre", "texte")} for d in recu.get("diapos") or []], a.debut, a.duree)
        ecrire_json(Path(a.cible) / "travail" / "horodatages.json", {
            "videos": [{"fichier": fichiers[f"video-{i}"], "segments": s} for i, s in enumerate(videos, 1)], "diapos": diapos})
        print(f"horodatages.json : {len(diapos)} changements de diapo, dont {sum(bool(d['texte']) for d in diapos)} avec texte")
