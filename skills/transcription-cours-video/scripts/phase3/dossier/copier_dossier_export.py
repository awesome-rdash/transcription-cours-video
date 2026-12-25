"""Livrer un cours ailleurs que dans son dossier d'export : sur une clé, dans un dossier synchronisé."""

from pathlib import Path

from phase3.dossier.ecrire_dossier_export import ecrire_dossier
from phase3.dossier.lier_entrees_du_cours import LOURDS
from phase3.dossier.lire_donnees_exportees import donnees_du_cours, images_du_pivot
from phase3.dossier.nommer_fichiers_export import CHEMIN_MAX, dossiers_du_cours, nom_fichier, prefixe_abrege
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import copier


def choisir_cible(pivot, destination, livraisons, pdf_seul):
    """Rend (cible, livraisons à noter avant de copier) : une livraison coupée peut être relancée."""
    cours, destination = pivot["cours"], Path(destination).expanduser().resolve()
    if pdf_seul:
        provisoire = pivot["etat"]["version"] == "provisoire"
        cible = destination / nom_fichier(prefixe_abrege(cours, destination), "pdf", ".pdf", provisoire=provisoire)
    else:
        cible = destination / dossiers_du_cours(cours)[-1]
        prefixe_abrege(cours, cible)  # refuse un chemin trop long avant de rien écrire
        if trop := [i for i in images_du_pivot(pivot) if len(str(cible / i)) > CHEMIN_MAX]:
            erreur(f"chemin trop long pour {len(trop)} image(s) : plus de {CHEMIN_MAX} caractères dans {cible}.")
    if cible.exists() and str(cible) not in livraisons:
        erreur(f"{cible} existe déjà, pas pour ce cours : compléter le titre ou le numéro, ou livrer ailleurs.")
    if not pdf_seul and not cible.exists():
        livraisons = renommer_l_ancienne(pivot, cible, livraisons)
    return cible, list(dict.fromkeys([*livraisons, str(cible)]))


def renommer_l_ancienne(pivot, cible, livraisons):
    """Le numéro a changé : le dossier livré au même endroit sous l'ancien nom devient le nouveau."""
    for ancienne in map(Path, livraisons):
        if ancienne.parent == cible.parent and ancienne.is_dir() and donnees_du_cours(ancienne, pivot["id"]):
            try:
                ancienne.rename(cible)
            except OSError as e:
                erreur(f"{ancienne} n'a pas pu devenir {cible} : {e}")
            return [n for n in livraisons if n != str(ancienne)]
    return livraisons


def livrer(source, pivot, cible, pdf, complet=False):
    """Une copie, jamais un lien : modifier un fichier livré ne doit pas toucher au cours."""
    legers = {k: v for k, v in pivot["fichiers"].items() if complet or k not in LOURDS}
    prefixe = prefixe_abrege(pivot["cours"], cible)
    ecrire_dossier(source, {**pivot, "fichiers": legers}, cible, prefixe, pdf, liens=False, copier_la_video=True)


def livrer_pdf(pdf, cible, livraisons):
    """Le PDF seul remplace celui qui a été livré au même endroit sous un ancien nom, « (provisoire) » compris."""
    try:
        copier(pdf, cible)
    except OSError as e:
        erreur(f"copie impossible, fichier ouvert ou dossier inaccessible ? Relancer ensuite. ({e})")
    for ancien in map(Path, livraisons):
        if ancien.suffix != ".pdf" or ancien.parent != cible.parent or ancien == cible:
            continue
        try:
            ancien.unlink(missing_ok=True)
        except OSError:
            print(f"Copie faite, mais l'ancienne est ouverte ailleurs : {ancien}")
            print("La fermer, puis relancer pour la retirer.")
