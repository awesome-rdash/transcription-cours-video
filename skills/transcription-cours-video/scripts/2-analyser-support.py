"""Remplace les captures de la vidéo par les pages du support projeté (PDF, PPTX, PPT, ODP), plus nettes.

    2-analyser-support.py remplacer <cours> <fichier> [<fichier> ...]   après 2-extraire-diapos.py
    2-analyser-support.py page      <cours> 3 7                         prend la page du support pour ces diapos
    2-analyser-support.py capture   <cours> 3 7                         remet la capture de la vidéo pour ces diapos

Seules les pages identiques à la capture sont prises d'office. Une page qui diffère par endroits (annotation, chiffre
changé, animation en cours, caméra dans un coin) est seulement proposée. Captures et pages restent dans travail/.
"""

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from commun import ecrire_json, erreur, hms, lire_json
from images import planches, sans_bandes

TAILLE = (320, 180)  # images comparées
SEUIL = 0.9  # ressemblance (corrélation, 1 = identique) pour prendre la page d'office
PROPOSE = 0.5  # en dessous, aucune page ne correspond
MARGE = 0.03  # avance minimale sur la deuxième page
RETOUCHE = 10  # écart de gris moyen d'un carré de 10 pixels : quelque chose diffère à cet endroit
LARGEUR = 1600
# shortcut: une diapo par page, projetée en plein cadre ;
# découper les pages si des supports à plusieurs diapos par page arrivent.


def bureautique():
    """Chemin de LibreOffice, ou None."""
    dossiers = [os.environ.get(v, "") for v in ("ProgramFiles", "ProgramFiles(x86)")]
    candidats = [
        shutil.which("soffice"),
        shutil.which("libreoffice"),
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        *(os.path.join(d, "LibreOffice", "program", "soffice.exe") for d in dossiers),
    ]
    return next((c for c in candidats if c and Path(c).is_file()), None)


def en_pdf(fichier, tmp):
    """Le fichier lui-même si c'est un PDF, sinon sa conversion par LibreOffice."""
    if fichier.suffix.lower() == ".pdf":
        return fichier
    if fichier.suffix.lower() not in {".pptx", ".ppt", ".odp"}:
        erreur(f"support non lu : {fichier.suffix}. Donner un PDF, PPTX, PPT ou ODP.")
    programme = bureautique()
    if not programme:
        erreur(
            f"LibreOffice est nécessaire pour lire {fichier.name}. "
            "Sans lui, exporter la présentation en PDF et donner ce PDF."
        )
    commande = [
        programme,
        # Profil à part : fonctionne même si LibreOffice est déjà ouvert.
        f"-env:UserInstallation={(Path(tmp) / 'profil').as_uri()}",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(tmp),
        str(fichier),
    ]
    subprocess.run(commande, capture_output=True, timeout=300)
    pdf = Path(tmp) / f"{fichier.stem}.pdf"
    if not pdf.exists():
        erreur(f"conversion de {fichier.name} impossible : l'exporter en PDF et donner ce PDF.")
    return pdf


def reduite(image):
    """Petite image grise et floue : la compression de la vidéo ne compte plus."""
    import numpy as np
    from PIL import ImageFilter

    return np.asarray(image.convert("L").resize(TAILLE).filter(ImageFilter.GaussianBlur(1.5)), np.float32)


def au_format(image, rapport):
    """Capture sans ses bandes. Si le format diffère encore de la page, garde le centre."""
    image = sans_bandes(image.convert("RGB"))
    largeur, hauteur = image.size
    if abs(largeur / hauteur / rapport - 1) < 0.03:
        return image
    l2, h2 = min(largeur, round(hauteur * rapport)), min(hauteur, round(largeur / rapport))
    return image.crop(((largeur - l2) // 2, (hauteur - h2) // 2, (largeur + l2) // 2, (hauteur + h2) // 2))


def ressemblances(capture, pages):
    """Corrélation avec chaque page, avec puis sans le décor commun, la plus basse des deux.

    Avec le décor, toutes les pages d'un même modèle se ressemblent ; sans lui, toutes les images sombres.
    """
    import numpy as np

    def correlation(a, b):
        a, b = a - a.mean(), b - b.mean()
        norme = float(np.sqrt((a * a).sum() * (b * b).sum()))
        return float((a * b).sum()) / norme if norme > 1 else 0.0

    decor = np.median(pages, axis=0) if len(pages) >= 5 else np.zeros_like(capture)
    return [min(correlation(capture, p), correlation(capture - decor, p - decor)) for p in pages]


def retouche(capture, page):
    """Plus grand écart local : annotation, contenu modifié ou pas encore affiché, caméra."""
    import numpy as np

    ecart = np.abs((capture - np.median(capture)) - (page - np.median(page)))
    return float(ecart.reshape(18, 10, 32, 10).mean(axis=(1, 3)).max())


def apparier(captures, pages):
    """Pour chaque capture : None, ou (indice de la page, note, sûre ou non)."""
    choix = []
    for c in captures:
        notes = ressemblances(c, pages)
        k, *autres = sorted(range(len(pages)), key=lambda k: -notes[k])
        if notes[k] < PROPOSE:
            choix.append(None)
            continue
        nette = not autres or notes[k] - notes[autres[0]] >= MARGE
        choix.append((k, notes[k], notes[k] >= SEUIL and nette and retouche(c, pages[k]) < RETOUCHE))
    return choix


def ouvrir_pages(fichiers, tmp):
    """Rend (PDF ouverts, pages de tous les supports : nom du fichier, numéro, page)."""
    import pypdfium2

    ouverts, pages = [], []
    for f in map(Path, fichiers):
        if not f.is_file():
            erreur(f"fichier introuvable : {f}")
        try:
            pdf = pypdfium2.PdfDocument(str(en_pdf(f, tmp)))
        except pypdfium2.PdfiumError:
            erreur(f"{f.name} ne s'ouvre pas : PDF abîmé ou protégé par un mot de passe.")
        ouverts.append(pdf)
        pages += [(f.name, n, pdf[n - 1]) for n in range(1, len(pdf) + 1)]
    if not pages:
        erreur("ce support n'a aucune page.")
    return ouverts, pages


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
        erreur("pas d'image de diapo : lancer d'abord « 2-extraire-diapos.py detecter » ou « horodatages ».")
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


def poser(dossier, d, choix):
    """Met la page ou la capture dans images/. Le texte de la page ne vaut que si c'est elle qu'on montre."""
    s = d.get("support")
    if not s or s["pris"] == choix:
        return False
    shutil.copyfile(dossier / s["image" if choix == "page" else "capture"], dossier / d["image"])
    s["pris"] = choix
    if "texte" in s:
        d["texte"] = s["texte"] if choix == "page" else None
    return True


def choisir(dossier, numeros, choix):
    """Montre la page ou la capture pour ces diapos. Rend celles qui ont changé."""
    dossier = Path(dossier)
    fiche = dossier / "travail" / "diapos.json"
    diapos = lire_json(fiche)
    changees = [d["n"] for d in diapos if d["n"] in numeros and poser(dossier, d, choix)]
    ecrire_json(fiche, diapos)
    planches(dossier, diapos)
    return changees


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


def comparer(dossier, diapos):
    """Planches de contrôle : à gauche la capture, à droite la page. Les pages seulement proposées d'abord."""
    from PIL import Image, ImageDraw, ImageFont

    for ancienne in (dossier / "travail").glob("support-*.png"):
        ancienne.unlink()
    faites = []
    diapos = sorted(diapos, key=lambda d: (d["support"]["pris"] == "page", d["n"]))
    for i in range(0, len(diapos), 8):
        planche = Image.new("RGB", (1560, 1240), "white")
        dessin = ImageDraw.Draw(planche)
        for k, d in enumerate(diapos[i : i + 8]):
            x, y, s = k % 2 * 785, k // 2 * 310, d["support"]
            for decalage, chemin in ((0, s["capture"]), (386, s["image"])):
                with Image.open(dossier / chemin) as im:
                    im = im.convert("RGB")
                    im.thumbnail((380, 280))
                    planche.paste(im, (x + decalage, y + 26))
            legende = f"{d['n']}   page {s['page']}" + ("" if s["pris"] == "page" else "   A CHOISIR")
            dessin.text((x + 4, y + 2), legende, fill="red", font=ImageFont.load_default(18))
        chemin = dossier / "travail" / f"support-{i // 8 + 1:02d}.png"
        planche.save(chemin)
        faites.append(chemin.name)
    return faites


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["remplacer", "page", "capture"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("elements", nargs="+")
    args = analyseur.parse_args()

    if args.action == "remplacer":
        annoncer(*remplacer(args.dossier, args.elements))
        return
    if not all(x.isdigit() for x in args.elements):
        erreur("donner les numéros des diapos, par exemple : 3 7.")
    print("Images changées :", choisir(args.dossier, {int(x) for x in args.elements}, args.action) or "aucune")


if __name__ == "__main__":
    main()
