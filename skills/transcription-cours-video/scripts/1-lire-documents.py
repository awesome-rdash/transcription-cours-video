"""Texte d'une ressource associée (PDF, PPTX, texte), page par page, dans travail/ressource.md.

1-lire-documents.py <cours> <fichier> [<fichier> ...]
"""

import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from commun import ecrire, erreur

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
PAGE_VIDE = "(aucun texte : page en image, à regarder dans le fichier)"


def pages_pptx(fichier):
    def numero(nom):
        return int(re.search(r"\d+", nom.rsplit("/", 1)[1])[0])

    def texte(diapo):
        paragraphes = ElementTree.fromstring(diapo).iter(A + "p")
        return "\n".join("".join(t.text or "" for t in p.iter(A + "t")) for p in paragraphes)

    with zipfile.ZipFile(fichier) as z:
        noms = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
        return [texte(z.read(n)) for n in sorted(noms, key=numero)]


def pages(fichier):
    """Texte de chaque page ; vide pour une page en image."""
    ext = fichier.suffix.lower()
    if ext == ".pdf":
        from pypdf import PdfReader

        return [p.extract_text() or "" for p in PdfReader(str(fichier)).pages]
    if ext == ".pptx":
        return pages_pptx(fichier)
    if ext in {".md", ".txt", ".csv"}:
        return [fichier.read_text(encoding="utf-8-sig")]
    erreur(f"format non lu : {ext}. Convertir en PDF, PPTX ou texte.")


def main():
    if len(sys.argv) < 3:
        erreur(__doc__)
    sortie, vides = [], 0
    for f in map(Path, sys.argv[2:]):
        for n, texte in enumerate(pages(f), 1):
            texte = "\n".join(ligne.strip() for ligne in texte.splitlines() if ligne.strip())
            vides += not texte
            sortie.append(f"## {f.name}, page {n}\n\n{texte or PAGE_VIDE}\n")
    ecrire(Path(sys.argv[1]) / "travail" / "ressource.md", "\n".join(sortie))
    mots = sum(len(s.split()) for s in sortie)
    print(f"travail/ressource.md : {len(sortie)} pages, dont {vides} sans texte, {mots} mots.")


if __name__ == "__main__":
    main()
