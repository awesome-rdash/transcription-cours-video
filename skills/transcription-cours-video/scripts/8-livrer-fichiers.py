"""Copie les fichiers finaux, puis supprime la vidéo si on ne la garde pas. L'audio est toujours gardé.

8-livrer-fichiers.py livrer   <cours> <dossier final> [--pdf-seul]   texte rédigé, ses images et le PDF
8-livrer-fichiers.py nettoyer <cours>                                supprime la vidéo
"""

import argparse
import re
import shutil
from pathlib import Path

from commun import (
    ecrire_json,
    erreur,
    fiche_du_cours,
    lire_json,
    refuser_ecoute_en_attente,
    refuser_sans_relecture,
)


def nom_pdf(infos):
    """S3 - UE 2.11 - CM 4 - Titre.pdf ; ce qui n'est pas connu disparaît."""
    semestre = str(infos.get("semestre") or "")
    morceaux = [
        f"S{semestre}" if semestre.isdigit() else semestre,
        f"UE {infos['ue_numero']}" if infos.get("ue_numero") else "",
        f"{infos.get('type') or ''} {infos['numero']}" if infos.get("numero") else "",
        infos["titre"][:120],
    ]
    # Les caractères interdits dans un nom de fichier Windows deviennent des espaces.
    propres = [" ".join(re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", m).split()) for m in morceaux]
    return " - ".join(m for m in propres if m) + ".pdf"


def copies_a_faire(dossier, infos, cible, pdf_seul):
    """{fichier du dossier de travail: sa copie}, sans les images."""
    pdf = dossier / "document.pdf"
    if pdf_seul:
        return {pdf: cible}
    copies = {dossier / "texte-redige.md": cible / "texte-redige.md"}
    if infos.get("pdf") or pdf.exists():
        copies[pdf] = cible / nom_pdf(infos)
    return copies


def retirer_anciens_pdf(livres, nouveau):
    """Le titre ou le numéro a changé : la nouvelle copie remplace celle livrée au même endroit sous l'ancien nom."""
    for ancien in map(Path, livres):
        if ancien.suffix != ".pdf" or ancien.parent != nouveau.parent or ancien == nouveau:
            continue
        try:
            ancien.unlink(missing_ok=True)
        except OSError:
            print(f"Copie faite, mais l'ancienne est ouverte ailleurs : {ancien}")
            print("La fermer, puis relancer pour la retirer.")


def livrer(dossier, final, pdf_seul=False):
    """Copie les fichiers finaux ; n'écrase que ce qui a été livré pour ce même cours."""
    dossier, final = Path(dossier).resolve(), Path(final).expanduser().resolve()
    refuser_ecoute_en_attente(dossier / "travail")
    fiche = fiche_du_cours(dossier)
    infos = lire_json(fiche)
    refuser_sans_relecture(infos)
    cible = final / (nom_pdf(infos) if pdf_seul else dossier.name)
    copies = copies_a_faire(dossier, infos, cible, pdf_seul)
    if manquants := [f.name for f in copies if not f.exists()]:
        erreur(f"pas encore produit : {', '.join(manquants)}.")
    livres = infos.get("livres", [])
    if cible.exists() and str(cible) not in livres:
        erreur(f"{cible} existe déjà et ne vient pas de ce cours : changer le titre ou le dossier.")

    # Noté avant la copie : une livraison coupée peut être relancée.
    cible_pdf = copies.get(dossier / "document.pdf")
    nouveaux = [str(c) for c in dict.fromkeys([cible, cible_pdf]) if c and str(c) not in livres]
    if nouveaux:
        ecrire_json(fiche, {**infos, "livres": [*livres, *nouveaux]})

    try:
        for source, copie in copies.items():
            copie.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, copie)
        if not pdf_seul and any((dossier / "images").glob("*")):
            shutil.copytree(dossier / "images", cible / "images", dirs_exist_ok=True)
    except OSError as e:
        erreur(f"copie incomplète, fichier ouvert ou dossier inaccessible ? Relancer ensuite. ({e})")
    if cible_pdf:
        retirer_anciens_pdf(livres, cible_pdf)
    return cible


def nettoyer(dossier):
    """Ne touche qu'aux vidéos que le skill a lui-même mises dans travail/."""
    travail = Path(dossier) / "travail"
    retires = [f for motif in ("video.*", "video-*.*") for f in travail.glob(motif)]
    for f in retires:
        f.unlink()
    return [f.name for f in retires]


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["livrer", "nettoyer"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("final", nargs="?")
    analyseur.add_argument("--pdf-seul", action="store_true")
    args = analyseur.parse_args()

    if args.action == "livrer":
        if not args.final:
            erreur("indiquer le dossier final.")
        print("Livré :", livrer(args.dossier, args.final, args.pdf_seul))
    else:
        print("Supprimés :", ", ".join(nettoyer(args.dossier)) or "rien")


if __name__ == "__main__":
    main()
