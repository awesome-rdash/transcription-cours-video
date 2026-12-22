"""Texte d'une ressource associée (PDF, PPTX, texte), page par page, dans travail/ressource.md.

    ressource.py <cours> <fichier> [<fichier> ...]
"""
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from commun import ecrire, erreur

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def pages(fichier):
    ext = fichier.suffix.lower()
    if ext == ".pdf":
        from pypdf import PdfReader
        return [p.extract_text() or "" for p in PdfReader(str(fichier)).pages]
    if ext == ".pptx":
        with zipfile.ZipFile(fichier) as z:
            noms = [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
            noms.sort(key=lambda n: int(re.search(r"\d+", n.rsplit("/", 1)[1])[0]))
            return ["\n".join("".join(t.text or "" for t in p.iter(A + "t")) for p in ElementTree.fromstring(z.read(n)).iter(A + "p")) for n in noms]
    if ext in {".md", ".txt", ".csv"}:
        return [fichier.read_text(encoding="utf-8-sig")]
    erreur(f"format non lu : {ext}. Convertir en PDF, PPTX ou texte.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        erreur(__doc__)
    sortie, vides = [], 0
    for f in map(Path, sys.argv[2:]):
        for n, texte in enumerate(pages(f), 1):
            texte = "\n".join(l.strip() for l in texte.splitlines() if l.strip())
            vides += not texte
            sortie.append(f"## {f.name}, page {n}\n\n{texte or '(aucun texte : page en image, à regarder dans le fichier)'}\n")
    ecrire(Path(sys.argv[1]) / "travail" / "ressource.md", "\n".join(sortie))
    print(f"travail/ressource.md : {len(sortie)} pages, dont {vides} sans texte, {sum(len(s.split()) for s in sortie)} mots.")
