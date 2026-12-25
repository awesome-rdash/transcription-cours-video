"""Remplacer les captures de la vidéo par les pages du support."""

import shutil
import tempfile

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from phase1.support.apparier_pages_captures import apparier, au_format, reduite
from phase1.support.choisir_page_ou_capture import poser
from phase1.support.ouvrir_pages_support import ouvrir_pages
from phase1.support.planches_de_comparaison import comparer
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire_json, lire_json
from socle.horodatages_affiches import hms
from sources_du_cours.garder_fichier_origine import garder_support
from sources_du_cours.planches_de_controle import planches

LARGEUR = 1600


def rattacher(chemins, d, page_du_support, note):
    """Garde dans sources/ la capture et la page trouvée ; c'est encore la capture qui est montrée."""
    dossier = chemins.dossier
    nom, numero, page = page_du_support
    image = f"{hms(d['debut'], '-')}_{round(d['debut'] * 10)}.png"
    d["support"] = {
        "fichier": nom,
        "page": numero,
        "note": round(note, 3),
        "pris": "capture",
        "capture": chemins.relatif(chemins.captures / image),
        "image": chemins.relatif(chemins.pages / image),
    }
    shutil.copyfile(dossier / d["image"], dossier / d["support"]["capture"])
    rendu = page.render(scale=LARGEUR / max(page.get_width(), page.get_height())).to_pil().convert("RGB")
    rendu.save(dossier / d["support"]["image"], optimize=True)
    if not (d.get("texte") or "").strip():
        d["support"]["texte"] = page.get_textpage().get_text_bounded().strip()


def remplacer(dossier, fichiers):
    """Rend (diapos avec image, planches de contrôle)."""
    from PIL import Image

    chemins = chemins_du_cours(dossier)
    dossier, diapos = chemins.dossier, lire_json(chemins.diapos)
    avec = [d for d in diapos or [] if d.get("image")]
    if not avec:
        erreur("pas d'image de diapo : extraire d'abord les diapos de la vidéo, par « detecter » ou « horodatages ».")
    for x in (chemins.captures, chemins.pages):
        x.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        ouverts, pages = ouvrir_pages(fichiers, tmp)
        noms = {f: garder_support(chemins, f) for f in dict.fromkeys(f for f, _, _ in pages)}
        # Tout est lisible : repartir des captures si un support était déjà en place.
        for d in avec:
            poser(dossier, d, "capture")
            d.pop("support", None)
        formats = [p.get_width() / p.get_height() for _, _, p in pages]
        format_courant = max(set(formats), key=formats.count)
        captures = []
        for d in avec:
            with Image.open(dossier / d["image"]) as im:
                captures.append(reduite(au_format(im, format_courant)))
        petites = [reduite(p.render(scale=640 / p.get_width()).to_pil()) for _, _, p in pages]
        for d, choix in zip(avec, apparier(captures, petites)):
            if choix is None:
                continue
            indice, note, sure = choix
            fichier, numero, page = pages[indice]
            rattacher(chemins, d, (noms[fichier], numero, page), note)
            if sure:
                poser(dossier, d, "page")
        # Les pages d'abord : pypdfium2 ne ferme pas proprement un PDF dont une page est ouverte.
        for objet in [*(p for _, _, p in pages), *ouverts]:
            objet.close()
    ecrire_json(chemins.diapos, diapos)
    planches(dossier, diapos)
    return avec, comparer(dossier, [d for d in avec if d.get("support")])


def annoncer(avec, faites):
    """Bilan de `remplacer`, avec les numéros des diapos à examiner."""
    montre = {d["n"]: (d.get("support") or {}).get("pris") for d in avec}
    prises, proposees, sans = ([n for n, pris in montre.items() if pris == p] for p in ("page", "capture", None))
    print(f"{len(prises)} diapos sur {len(avec)} remplacées par la page du support.")
    if proposees:
        print(f"Page proposée seulement, la capture diffère par endroits : {proposees}")
    if sans:
        print(
            f"Capture gardée, aucune page ne correspond : {sans} (normal pour une caméra ; "
            "pour tout le cours : mauvais support, ou plusieurs diapos par page)"
        )
    print("Planches de contrôle dans sources/ :", ", ".join(faites) or "aucune")
