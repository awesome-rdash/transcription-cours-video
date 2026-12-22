"""Une image par diapo, avec son horodatage.

    diapos.py detecter    <cours> [vidéo] [--seuil 0.04]     cherche les changements d'image
    diapos.py horodatages <cours> [vidéo] [< liste.json]     part des horodatages de la plateforme :
                                                             travail/horodatages.json (recuperer.py page), sinon
                                                             [{"t": 12.5, "titre": "", "texte": ""}, ...]
Sans <vidéo> : celles récupérées par « recuperer.py page », calées sur l'audio.
    diapos.py titrer      <cours>  < titres.json             {"1": "Titre", "2": null}, null = pas une
                                                             diapo, fondue dans la précédente
"""
import argparse
import json
import sys
from pathlib import Path

from commun import ecrire_json, erreur, hms, lire_json, slug

L, H = 160, 90          # vignettes comparées
ECART = 25              # un pixel a changé au-delà de cet écart de gris (0-255)
SEUIL = 0.04            # part de pixels changés pour parler d'une autre image
PERTE = 0.12            # part du contenu qui peut disparaître sur une même diapo
DUREE_MIN = 4           # secondes ; en dessous c'est une transition


def changes(a, b):
    import numpy as np
    return np.abs(a.astype(np.int16) - b.astype(np.int16)) > ECART


def hors_bandes(vignettes):
    """Exclut lignes et colonnes toujours noires : comptées comme contenu, les bandes feraient paraître pareilles deux diapos différentes."""
    import numpy as np
    clair = np.max(vignettes, axis=0) > 24
    zone = np.outer(clair.any(1), clair.any(0))
    return zone if zone.any() else np.ones_like(zone)


def zone_fixe(vignettes):
    """Exclut les bandes et ce qui bouge sans arrêt, comme la caméra de l'intervenant dans un coin."""
    import numpy as np
    utile = hors_bandes(vignettes)
    if len(vignettes) < 20:
        return utile
    mouvement = np.zeros(vignettes[0].shape, np.int32)
    for a, b in zip(vignettes, vignettes[1:]):
        mouvement += np.abs(a.astype(np.int16) - b.astype(np.int16)) > 8
    fixe = mouvement < 0.3 * (len(vignettes) - 1)
    return fixe & utile if (fixe & utile).mean() > 0.2 else utile


def detecter(vignettes, temps, seuil=SEUIL):
    """Plages stables [(debut, indice de la dernière vignette)], transitions retirées."""
    fixe = zone_fixe(vignettes)
    coupes = [0] + [i for i in range(1, len(vignettes)) if changes(vignettes[i - 1], vignettes[i])[fixe].mean() > seuil]
    plages = [(a, b - 1) for a, b in zip(coupes, coupes[1:] + [len(vignettes)])]
    diapos, attente = [], None
    for a, b in plages:
        fin = temps[b + 1] if b + 1 < len(temps) else temps[b]
        if fin - temps[a] < DUREE_MIN:
            attente = temps[a] if attente is None else attente
            continue
        diapos.append((temps[a] if attente is None else attente, b))
        attente = None
    if attente is not None and not diapos:
        diapos.append((temps[0], len(vignettes) - 1))
    return diapos, fixe


def meme_diapo(a, b, fixe=None):
    """Vrai si b montre a, éventuellement complétée : une animation ajoute, elle n'efface pas."""
    import numpy as np
    fixe = hors_bandes([a, b]) if fixe is None else fixe
    fond, fond_b = (int(np.bincount(x[fixe].ravel(), minlength=256).argmax()) for x in (a, b))
    if abs(fond - fond_b) > ECART:
        return False
    encre = (np.abs(a.astype(np.int16) - fond) > ECART) & fixe
    if not encre.any():
        return not changes(a, b)[fixe].any()
    return bool(changes(a, b)[encre].mean() <= PERTE)


def meme_texte(a, b):
    """Sans image : même titre (ou titre absent) et texte repris en entier."""
    ta, tb = (a.get("titre") or "").strip(), (b.get("titre") or "").strip()
    xa, xb = " ".join((a.get("texte") or "").split()), " ".join((b.get("texte") or "").split())
    return (ta == tb and xa in xb) or (not tb and not xb)


def titres_differents(a, b):
    """Une seule dose change parfois entre deux diapos : le titre les sépare mieux que l'image."""
    ta, tb = (" ".join((x.get("titre") or "").split()).casefold() for x in (a, b))
    return bool(ta and tb and ta != tb)


def dedoublonner(diapos, pareil):
    """Garde le début de la première version et le contenu de la dernière, la plus complète."""
    gardees = []
    for d in diapos:
        if gardees and pareil(gardees[-1], d):
            ancienne = gardees[-1]
            gardees[-1] = {**ancienne, **{k: v for k, v in d.items() if not (v is None or isinstance(v, str) and not v)}, "debut": ancienne["debut"]}
        else:
            gardees.append(dict(d))
    return gardees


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


def lire_sources(dossier, video):
    """Vidéos et leur calage sur l'audio : [début dans le cours, début dans la vidéo, fin dans le cours]."""
    if video:
        return [{"fichier": video, "segments": [[0, 0, float("inf")]]}]
    travail = Path(dossier) / "travail"
    recues = (lire_json(travail / "horodatages.json") or {}).get("videos") or []
    return [{**v, "fichier": travail / v["fichier"]} for v in recues]


def placer(t, sources):
    """Instant du cours vers (numéro de vidéo, instant dans cette vidéo)."""
    for i, v in enumerate(sources):
        for c, dans_video, f in v["segments"]:
            if c <= t <= f:
                return i, t - c + dans_video
    return None


def dernier_visible(debut, t, sources):
    """t s'il est filmé, sinon le dernier instant filmé depuis le début de la diapo."""
    if placer(t, sources):
        return t
    return max((f - 0.1 for v in sources for c, _, f in v["segments"] if debut < f <= t), default=t)


def vers_cours(t, segments):
    """Instant de la vidéo vers instant du cours ; None pour ce qui a été coupé au montage."""
    return next((t - v + c for c, v, f in segments if v <= t <= v + f - c), None)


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


def nom_image(d):
    return f"{d['n']:03d}_{hms(d['debut'], '-')}_{slug(d.get('titre')) or 'sans-titre'}.png"


def sans_bandes(image):
    """Retire les bandes noires. Une diapo à fond noir est laissée entière : ses bords ne sont pas nets."""
    clair = image.convert("L").point(lambda v: 255 if v > 24 else 0)
    boite = clair.getbbox()
    if not boite or boite == (0, 0, *image.size):
        return image
    net = clair.crop(boite)
    l, h = net.size
    bords = [net.crop(b) for b in ((0, 0, 1, h), (l - 1, 0, l, h), (0, 0, l, 1), (0, h - 1, l, h))]
    return image.crop(boite) if all(b.histogram()[255] > 0.5 * b.width * b.height for b in bords) else image


def enregistrer(dossier, diapos, images):
    from PIL import Image
    dossier = Path(dossier)
    for ancienne in (dossier / "images").glob("*.png"):
        ancienne.unlink()
    for n, (image, d) in enumerate(zip(images, diapos), 1):    # images d'abord : va au bout et ferme la vidéo
        d["n"], d["debut"] = n, round(d["debut"], 1)
        d["image"] = None
        if image is not None:
            d["image"] = "images/" + nom_image(d)
            pil = sans_bandes(image.to_image())
            pil.thumbnail((1280, 1280), Image.LANCZOS)
            pil.save(dossier / d["image"], optimize=True)
    ecrire_json(dossier / "travail" / "diapos.json", diapos)
    return planches(dossier, diapos)


def planches(dossier, diapos):
    """Planches de 9 diapos numérotées : une seule image à lire pour donner les titres."""
    from PIL import Image, ImageDraw, ImageFont
    for ancienne in (dossier / "travail").glob("planche-*.png"):
        ancienne.unlink()
    a_voir = [d for d in diapos if d["image"]]
    faites = []
    for i in range(0, len(a_voir), 9):
        planche = Image.new("RGB", (1560, 980), "white")
        dessin = ImageDraw.Draw(planche)
        for k, d in enumerate(a_voir[i:i + 9]):
            x, y = k % 3 * 520, k // 3 * 326
            with Image.open(dossier / d["image"]) as im:
                im = im.convert("RGB")
                im.thumbnail((512, 290))
                planche.paste(im, (x + 4, y + 30))
            dessin.text((x + 6, y + 4), f"{d['n']}   {hms(d['debut'])}", fill="red", font=ImageFont.load_default(20))
        chemin = dossier / "travail" / f"planche-{i // 9 + 1:02d}.png"
        planche.save(chemin)
        faites.append(chemin.name)
    return faites


def titrer(dossier, titres):
    dossier = Path(dossier)
    if any((dossier / "travail" / "lots").glob("*.redige.md")):
        erreur("la rédaction a commencé : changer les diapos décalerait les numéros.")
    diapos = lire_json(dossier / "travail" / "diapos.json")
    gardees = []
    for d in diapos:
        cle = str(d["n"])
        if cle in titres and titres[cle] is None and (gardees or len(diapos) > 1):
            if d["image"]:
                (dossier / d["image"]).unlink(missing_ok=True)
            continue
        d["titre"] = titres.get(cle) or d.get("titre")
        gardees.append(d)
    if gardees:
        gardees[0]["debut"] = min(gardees[0]["debut"], diapos[0]["debut"])
    for n, d in enumerate(gardees, 1):
        d["n"] = n
        if d["image"]:
            nouveau = "images/" + nom_image(d)
            (dossier / d["image"]).replace(dossier / nouveau)
            d["image"] = nouveau
    ecrire_json(dossier / "travail" / "diapos.json", gardees)
    return gardees


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("action", choices=["detecter", "horodatages", "titrer"])
    a.add_argument("dossier")
    a.add_argument("video", nargs="?")
    a.add_argument("--seuil", type=float, default=SEUIL)
    a = a.parse_args()
    if not (Path(a.dossier) / "travail" / "infos.json").exists():
        erreur("indiquer un dossier créé par cours.py.")
    if a.action != "titrer" and any((Path(a.dossier) / "travail" / "lots").glob("*.redige.md")):
        erreur("la rédaction a commencé : refaire les diapos décalerait les numéros.")
    if a.action == "titrer":
        gardees = titrer(a.dossier, json.load(sys.stdin))
        print(f"{len(gardees)} diapos titrées.")
        sys.exit()
    sources = lire_sources(a.dossier, a.video)
    if a.action == "detecter":
        if not sources:
            erreur("indiquer la vidéo.")
        vues = []
        for v in sources:
            vues += [(t, x) for x, t in ((x, vers_cours(t, v["segments"])) for x, t in zip(*parcourir(v["fichier"]))) if t is not None]
        if not vues:
            erreur("aucune image lisible dans cette vidéo.")
        temps, vignettes = map(list, zip(*sorted(vues, key=lambda x: x[0])))
        plages, fixe = detecter(vignettes, temps, a.seuil)
        brutes = [{"debut": t, "titre": None, "texte": None, "i": i} for t, i in plages]
        diapos = dedoublonner(brutes, lambda x, y: meme_diapo(vignettes[x["i"]], vignettes[y["i"]], fixe))
        images = lire_images(sources, [temps[d.pop("i")] for d in diapos])
    else:
        recu = lire_json(Path(a.dossier) / "travail" / "horodatages.json") or {"diapos": json.load(sys.stdin)}
        brutes = sorted(({"debut": float(x["t"]), "titre": x.get("titre"), "texte": x.get("texte")} for x in recu["diapos"]), key=lambda d: d["debut"])
        if not brutes:
            erreur("la plateforme ne donne pas d'horodatages : utiliser « detecter ».")
        # Juste avant le changement suivant : toutes les animations sont passées.
        duree = lire_json(Path(a.dossier) / "travail" / "infos.json").get("duree") or 0
        fins = [max(d["debut"], s["debut"] - 0.7) for d, s in zip(brutes, brutes[1:])] + [max(brutes[-1]["debut"] + 2, duree - 1)]
        fins = [dernier_visible(d["debut"], t, sources) for d, t in zip(brutes, fins)]
        for image, d, t in zip(lire_images(sources, fins), brutes, fins):
            d["t_image"], d["v"] = t, None if image is None else vignette(image)
        diapos = dedoublonner(brutes, lambda x, y: meme_texte(x, y) if x["v"] is None or y["v"] is None else not titres_differents(x, y) and meme_diapo(x["v"], y["v"]))
        images = lire_images(sources, [d.pop("t_image") for d in diapos])
        for d in diapos:
            del d["v"]
    faites = enregistrer(a.dossier, diapos, images)
    print(f"{len(brutes)} changements, {len(diapos)} diapos gardées.")
    if sans := [d["n"] for d in diapos if not d["image"]]:
        print(f"Sans image : diapos {sans}")
    print("Planches à lire dans travail/ :", ", ".join(faites) or "aucune (pas d'image)")
