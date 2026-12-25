"""La copie des fichiers finaux dans le dossier de l'utilisateur."""

import shutil
from pathlib import Path

from cours.dossier import fiche_du_cours
from cours.verrous import refuser_ecoute_en_attente, refuser_sans_relecture
from livraison.nom import nom_pdf
from socle.console import erreur
from socle.fichiers import ecrire_json, lire_json


def copies_a_faire(dossier, infos, cible, pdf_seul):
    """{fichier du dossier de travail: sa copie}, sans les images."""
    pdf = dossier / "document.pdf"
    if pdf_seul:
        return {pdf: cible}
    copies = {dossier / nom: cible / nom for nom in ("texte-redige.md", "resume.md")}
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
