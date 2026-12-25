"""Ouvrir le support fourni (PDF, PPTX, PPT, ODP) page par page."""

import os
import shutil
import subprocess
from pathlib import Path

from socle.console_du_script import erreur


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


def ouvrir_pages(fichiers, tmp):
    """Rend (PDF ouverts, {fichier donné: son PDF}, pages de tous les supports : fichier donné, numéro, page)."""
    import pypdfium2

    ouverts, pdfs, pages = [], {}, []
    for f in map(Path, fichiers):
        if not f.is_file():
            erreur(f"fichier introuvable : {f}")
        pdfs[f] = en_pdf(f, tmp)
        try:
            pdf = pypdfium2.PdfDocument(str(pdfs[f]))
        except pypdfium2.PdfiumError:
            erreur(f"{f.name} ne s'ouvre pas : PDF abîmé ou protégé par un mot de passe.")
        ouverts.append(pdf)
        pages += [(f, n, pdf[n - 1]) for n in range(1, len(pdf) + 1)]
    if not pages:
        erreur("ce support n'a aucune page.")
    return ouverts, pdfs, pages
