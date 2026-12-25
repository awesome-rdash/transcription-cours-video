"""Remplacer les captures de la vidéo par les pages du support."""

import shutil
import tempfile
from pathlib import Path

from diapos.support.appariement import apparier, au_format, reduite
from diapos.support.choix import poser
from diapos.support.comparaison import comparer
from diapos.support.conversion import ouvrir_pages
from socle.console import erreur
from socle.fichiers import ecrire_json, lire_json
from socle.temps import hms
from sources_du_cours.planches_de_controle import planches

LARGEUR = 1600


def rattacher(dossier, d, page_du_support, note):
    """Garde dans travail/ la capture et la page trouvée ; c'est encore la capture qui est montrée."""
    nom, numero, page = page_du_support
    image = f"{hms(d['debut'], '-')}_{round(d['debut'] * 10)}.png"
    d["support"] = {
        "fichier": nom,
        "page": numero,
        "note": round(note, 3),
        "pris": "capture",
        "capture": f"travail/captures/{image}",
        "image": f"travail/pages/{image}",
    }
    shutil.copyfile(dossier / d["image"], dossier / d["support"]["capture"])
    rendu = page.render(scale=LARGEUR / max(page.get_width(), page.get_height())).to_pil().convert("RGB")
    rendu.save(dossier / d["support"]["image"], optimize=True)
    if not (d.get("texte") or "").strip():
        d["support"]["texte"] = page.get_textpage().get_text_bounded().strip()


def remplacer(dossier, fichiers):
    """Rend (diapos avec image, planches de contrôle)."""
    from PIL import Image

    dossier = Path(dossier)
    fiche = dossier / "travail" / "diapos.json"
    diapos = lire_json(fiche)
    avec = [d for d in diapos or [] if d.get("image")]
    if not avec:
        erreur("pas d'image de diapo : extraire d'abord les diapos de la vidéo, par « detecter » ou « horodatages ».")
    for x in ("captures", "pages"):
        (dossier / "travail" / x).mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        ouverts, pages = ouvrir_pages(fichiers, tmp)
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
            rattacher(dossier, d, pages[indice], note)
            if sure:
                poser(dossier, d, "page")
        # Les pages d'abord : pypdfium2 ne ferme pas proprement un PDF dont une page est ouverte.
        for objet in [*(p for _, _, p in pages), *ouverts]:
            objet.close()
    ecrire_json(fiche, diapos)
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
    print("Planches de contrôle dans travail/ :", ", ".join(faites) or "aucune")
