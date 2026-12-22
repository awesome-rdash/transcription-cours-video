"""Remplace les captures de la vidéo par les pages du support projeté (PDF, PPTX, PPT, ODP), plus nettes.

    support.py remplacer <cours> <fichier> [<fichier> ...]   après « diapos.py detecter » ou « horodatages »
    support.py page      <cours> 3 7                         prend la page du support pour ces diapos
    support.py capture   <cours> 3 7                         remet la capture de la vidéo pour ces diapos

Seules les pages identiques à la capture sont prises d'office. Une page qui diffère par endroits (annotation, chiffre
changé, animation en cours, caméra dans un coin) est seulement proposée. Captures et pages restent dans travail/.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from commun import ecrire_json, erreur, hms, lire_json
from diapos import planches, sans_bandes

TAILLE = (320, 180)     # images comparées
SEUIL = 0.9             # ressemblance (corrélation, 1 = identique) pour prendre la page d'office
PROPOSE = 0.5           # en dessous, aucune page ne correspond
MARGE = 0.03            # avance minimale sur la deuxième page
RETOUCHE = 10           # écart de gris moyen d'un carré de 10 pixels : quelque chose diffère à cet endroit
LARGEUR = 1600
# shortcut: une diapo par page, projetée en plein cadre ; découper les pages si des supports à plusieurs diapos par page arrivent.


def bureautique():
    noms = [shutil.which("soffice"), shutil.which("libreoffice"), "/Applications/LibreOffice.app/Contents/MacOS/soffice"]
    noms += [os.path.join(os.environ.get(v, ""), "LibreOffice", "program", "soffice.exe") for v in ("ProgramFiles", "ProgramFiles(x86)")]
    return next((n for n in noms if n and Path(n).is_file()), None)


def en_pdf(fichier, tmp):
    if fichier.suffix.lower() == ".pdf":
        return fichier
    if fichier.suffix.lower() not in {".pptx", ".ppt", ".odp"}:
        erreur(f"support non lu : {fichier.suffix}. Donner un PDF, PPTX, PPT ou ODP.")
    programme = bureautique()
    if not programme:
        erreur(f"LibreOffice est nécessaire pour lire {fichier.name}. Sans lui, exporter la présentation en PDF et donner ce PDF.")
    # Profil à part : fonctionne même si LibreOffice est déjà ouvert.
    subprocess.run([programme, f"-env:UserInstallation={(Path(tmp) / 'profil').as_uri()}", "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(fichier)],
                   capture_output=True, timeout=300)
    pdf = Path(tmp) / f"{fichier.stem}.pdf"
    if not pdf.exists():
        erreur(f"conversion de {fichier.name} impossible : l'exporter en PDF et donner ce PDF.")
    return pdf


def reduite(image):
    import numpy as np
    from PIL import ImageFilter
    return np.asarray(image.convert("L").resize(TAILLE).filter(ImageFilter.GaussianBlur(1.5)), np.float32)


def au_format(image, rapport):
    """Capture sans ses bandes. Si le format diffère encore de la page, garde le centre."""
    image = sans_bandes(image.convert("RGB"))
    l, h = image.size
    if abs(l / h / rapport - 1) < 0.03:
        return image
    l2, h2 = min(l, round(h * rapport)), min(h, round(l / rapport))
    return image.crop(((l - l2) // 2, (h - h2) // 2, (l + l2) // 2, (h + h2) // 2))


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


def remplacer(dossier, fichiers):
    import pypdfium2
    from PIL import Image
    dossier = Path(dossier)
    fiche = dossier / "travail" / "diapos.json"
    diapos = lire_json(fiche)
    avec = [d for d in diapos or [] if d.get("image")]
    if not avec:
        erreur("pas d'image de diapo : lancer d'abord « diapos.py detecter » ou « horodatages ».")
    for x in ("captures", "pages"):
        (dossier / "travail" / x).mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        pages = []                       # (nom du fichier, numéro, page)
        ouverts = []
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
        rapport = [p.get_width() / p.get_height() for _, _, p in pages]
        petites = [reduite(p.render(scale=640 / p.get_width()).to_pil()) for _, _, p in pages]
        # Tout est lisible : repartir des captures si un support était déjà en place.
        for d in avec:
            poser(dossier, d, "capture")
            d.pop("support", None)
        captures = []
        for d in avec:
            with Image.open(dossier / d["image"]) as im:
                captures.append(reduite(au_format(im, max(set(rapport), key=rapport.count))))
        choix = apparier(captures, petites)
        for d, c in zip(avec, choix):
            if c is None:
                continue
            nom, n, page = pages[c[0]]
            cle = f"{hms(d['debut'], '-')}_{round(d['debut'] * 10)}.png"
            d["support"] = {"fichier": nom, "page": n, "note": round(c[1], 3), "pris": "capture", "capture": f"travail/captures/{cle}", "image": f"travail/pages/{cle}"}
            shutil.copyfile(dossier / d["image"], dossier / d["support"]["capture"])
            page.render(scale=LARGEUR / max(page.get_width(), page.get_height())).to_pil().convert("RGB").save(dossier / d["support"]["image"], optimize=True)
            if not (d.get("texte") or "").strip():
                d["support"]["texte"] = page.get_textpage().get_text_bounded().strip()
            if c[2]:
                poser(dossier, d, "page")
        for _, _, p in pages:
            p.close()
        for pdf in ouverts:
            pdf.close()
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
    dossier = Path(dossier)
    fiche = dossier / "travail" / "diapos.json"
    diapos = lire_json(fiche)
    changees = [d["n"] for d in diapos if d["n"] in numeros and poser(dossier, d, choix)]
    ecrire_json(fiche, diapos)
    planches(dossier, diapos)
    return changees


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
        for k, d in enumerate(diapos[i:i + 8]):
            x, y, s = k % 2 * 785, k // 2 * 310, d["support"]
            for decalage, chemin in ((0, s["capture"]), (386, s["image"])):
                with Image.open(dossier / chemin) as im:
                    im = im.convert("RGB")
                    im.thumbnail((380, 280))
                    planche.paste(im, (x + decalage, y + 26))
            dessin.text((x + 4, y + 2), f"{d['n']}   page {s['page']}{'' if s['pris'] == 'page' else '   A CHOISIR'}", fill="red", font=ImageFont.load_default(18))
        chemin = dossier / "travail" / f"support-{i // 8 + 1:02d}.png"
        planche.save(chemin)
        faites.append(chemin.name)
    return faites


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("action", choices=["remplacer", "page", "capture"])
    a.add_argument("dossier")
    a.add_argument("elements", nargs="+")
    a = a.parse_args()
    if a.action != "remplacer":
        if not all(x.isdigit() for x in a.elements):
            erreur("donner les numéros des diapos, par exemple : 3 7.")
        print("Images changées :", choisir(a.dossier, {int(x) for x in a.elements}, a.action) or "aucune")
        sys.exit()
    avec, faites = remplacer(a.dossier, a.elements)
    par = lambda f: [d["n"] for d in avec if f(d.get("support"))]
    print(f"{len(par(lambda s: s and s['pris'] == 'page'))} diapos sur {len(avec)} remplacées par la page du support.")
    if n := par(lambda s: s and s["pris"] == "capture"):
        print(f"Page proposée seulement, la capture diffère par endroits : {n}")
    if n := par(lambda s: not s):
        print(f"Capture gardée, aucune page ne correspond : {n} (normal pour une caméra ; pour tout le cours : mauvais support, ou plusieurs diapos par page)")
    print("Planches de contrôle dans travail/ :", ", ".join(faites) or "aucune")
