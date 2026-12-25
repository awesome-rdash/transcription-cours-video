"""Lire les images d'une vidéo."""

from phase1.diapos.caler_instants_video import placer
from socle.console_du_script import erreur

L, H = 160, 90  # vignettes comparées


def vignette(image):
    import numpy as np

    return np.asarray(image.reformat(width=L, height=H, format="gray").to_ndarray(), np.uint8)[:H, :L].copy()


def ouvrir(video):
    import av

    c = av.open(str(video))
    piste = next((p for p in c.streams.video if not p.disposition & av.stream.Disposition.attached_pic), None)
    if piste is None:
        erreur("ce fichier n'a pas d'image : continuer sans diapos.")
    piste.thread_type = "AUTO"
    return c, piste


def parcourir(video, pas=2.0):
    """Vignettes toutes les `pas` secondes ; seules les images clés sont décodées si elles suffisent."""
    c, piste = ouvrir(video)
    cles, dernier = 0, 0.0
    for paquet in c.demux(piste):
        if paquet.pts is None:
            continue
        cles, dernier = cles + paquet.is_keyframe, float(paquet.pts * paquet.time_base)
        if dernier > 300:
            break
    c.close()
    c, piste = ouvrir(video)
    if cles and dernier / cles <= 5:
        piste.codec_context.skip_frame = "NONKEY"
    vignettes, temps = [], []
    for image in c.decode(piste):
        if image.time is not None and (not temps or image.time - temps[-1] >= pas):
            vignettes.append(vignette(image))
            temps.append(image.time)
    c.close()
    return vignettes, temps


def lire_images(sources, instants):
    """Image affichée à chaque instant du cours, ou None si aucune vidéo ne le couvre."""
    ouverts = {}
    try:
        for instant in instants:
            place = placer(instant, sources)
            if place is None:
                yield None
                continue
            i, t = place
            if i not in ouverts:
                ouverts[i] = ouvrir(sources[i]["fichier"])
            c, piste = ouverts[i]
            c.seek(int(max(t, 0) / piste.time_base), stream=piste)
            derniere = None
            for image in c.decode(piste):
                if image.time is not None and image.time > t + 0.05 and derniere is not None:
                    break
                derniere = image
                if image.time is not None and image.time >= t:
                    break
            yield derniere
    finally:
        for c, _ in ouverts.values():
            c.close()
