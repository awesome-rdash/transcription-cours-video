"""Récupérer une piste audio ou vidéo depuis un fichier, un flux ou YouTube, sans la réencoder."""

import re
import sys
from pathlib import Path

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.fiche_du_cours import completer
from phase1.recuperation.acces_youtube import est_youtube, telecharger_youtube
from phase1.recuperation.lire_presse_papiers import lire_presse_papiers
from socle.console_du_script import erreur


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


def choisir_piste(entree, genre):
    """La vidéo la plus large : un flux HLS propose souvent plusieurs tailles."""
    import av

    if genre == "audio":
        pistes = list(entree.streams.audio)
    else:
        couverture = av.stream.Disposition.attached_pic
        pistes = [p for p in entree.streams.video if not p.disposition & couverture]
    if not pistes:
        erreur(f"cette source n'a pas de piste {genre}.")
    return pistes[0] if genre == "audio" else max(pistes, key=lambda p: p.codec_context.width)


def extension(piste, genre):
    if piste.codec_context.name == "aac":
        return ".m4a"
    return ".mka" if genre == "audio" else ".mkv"


def copier_paquets(entree, piste, sortie, origine, debut, duree):
    """Rend la fin de l'extrait en secondes, ou None si rien n'a été copié."""
    import av

    fin, commence = 0, False
    with av.open(str(sortie), "w") as s:
        copie = s.add_stream_from_template(piste)
        for paquet in entree.demux(piste):
            if paquet.dts is None or paquet.pts is None:
                continue
            t = float(paquet.pts * paquet.time_base) - origine - debut
            # Une vidéo ne se lit qu'à partir d'une image clé.
            if not commence and (t < 0 or (piste.type == "video" and not paquet.is_keyframe)):
                continue
            if duree and t >= duree:
                break
            commence = True
            decalage = round((origine + debut) / paquet.time_base)
            paquet.pts, paquet.dts = paquet.pts - decalage, paquet.dts - decalage
            paquet.stream = copie
            s.mux(paquet)
            fin = max(fin, t)
    return fin if commence else None


def copier(source, dossier, genre, debut=0, duree=None, nom=None):
    """Copie une piste sans la réencoder ; avec debut, l'extrait commence à 0."""
    import av

    options = {"reconnect": "1", "reconnect_streamed": "1"} if source.startswith("http") else {}
    with av.open(source, options=options) as entree:
        piste = choisir_piste(entree, genre)
        sortie = chemins_du_cours(dossier).sources / ((nom or genre) + extension(piste, genre))
        partiel = sortie.with_name(f"partiel-{sortie.name}")
        origine = (entree.start_time or 0) / 1e6
        # Un saut dans un flux HLS peut tomber sur la fin du flux : lire depuis le début.
        if debut and "://" not in source:
            entree.seek(int((origine + debut) * 1e6))
        fin = copier_paquets(entree, piste, partiel, origine, debut, duree)
        if fin is None:
            partiel.unlink(missing_ok=True)
            erreur("rien à récupérer à cet endroit de la vidéo.")
        partiel.replace(sortie)
    return sortie, fin


def recuperer(cours, nom, source, debut=0, duree=None):
    """Met une piste dans sources/ (`nom` : audio, video, video-1...). Rend le nom du fichier."""
    genre = nom.split("-")[0]
    try:
        if est_youtube(source):
            if debut or duree:
                erreur("pas d'extrait direct depuis YouTube : récupérer la vidéo, puis relancer sur le fichier.")
            fichier, fin = telecharger_youtube(source, cours, genre)
        else:
            if "://" not in source and not Path(source).is_file():
                erreur(f"fichier introuvable : {source}")
            fichier, fin = copier(source, cours, genre, debut, duree, nom)
    except Exception as e:
        # Les erreurs réseau citent l'adresse du flux : ne pas la laisser passer.
        message = str(e).replace(source, "<adresse masquée>") if "://" in source else str(e)
        erreur(f"{nom}, {type(e).__name__} : " + re.sub(r"https?://\S+", "<adresse masquée>", message))
    if genre == "audio":
        completer(cours, {"duree": round(fin)})
    print(f"{fichier.name} : {fichier.stat().st_size / 1e6:.0f} Mo, {fin / 60:.1f} min")
    return fichier.name
