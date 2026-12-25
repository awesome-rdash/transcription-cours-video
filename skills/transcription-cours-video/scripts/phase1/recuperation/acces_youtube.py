"""YouTube, par yt_dlp : reconnaître une adresse, lister, télécharger une piste."""

import re
from pathlib import Path

from dossier_du_cours.chemins_du_cours import chemins_du_cours


def est_youtube(source):
    return bool(re.match(r"https?://([\w-]+\.)*(youtube\.com|youtu\.be)/", source))


def youtube(**options):
    import yt_dlp

    return yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "noprogress": True, **options})


def date_iso(aaaammjj):
    return f"{aaaammjj[:4]}-{aaaammjj[4:6]}-{aaaammjj[6:]}" if aaaammjj else None


def lister_youtube(url):
    infos = youtube(extract_flat="in_playlist").extract_info(url, download=False)
    return [
        {
            "titre": v.get("title"),
            "date": date_iso(v.get("upload_date")),
            "duree": v.get("duration"),
            "lien": f"https://www.youtube.com/watch?v={v['id']}",
            "intervenants": [{"nom": nom}] if (nom := v.get("channel") or v.get("uploader")) else [],
        }
        for v in infos.get("entries") or [infos]
    ]


def telecharger_youtube(source, dossier, genre):
    formats = {
        "audio": "bestaudio[ext=m4a]/bestaudio",
        "video": "bestvideo[height<=1080][ext=mp4]/bestvideo[height<=1080]",
    }
    modele = str(chemins_du_cours(dossier).sources / f"{genre}.%(ext)s")
    ydl = youtube(format=formats[genre], outtmpl=modele, noplaylist=True)
    infos = ydl.extract_info(source, download=True)
    return Path(ydl.prepare_filename(infos)), infos.get("duration") or 0
