"""Écrire un dossier d'export : le PDF, le fichier des cartes, les images et les entrées du cours, puis leur liste."""

from phase3.cartes.preparer_cours_pour_cartes import preparer
from phase3.dossier.lier_entrees_du_cours import poser_entrees
from phase3.dossier.lire_donnees_exportees import donnees_du_cours, fichiers_poses, images_du_pivot, noms_listes
from phase3.dossier.nommer_fichiers_export import nom_fichier
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import copier, ecrire, ecrire_json


def ecrire_dossier(source, pivot, dossier, prefixe, pdf=None, **entrees):
    """`source` : le dossier du cours. `pdf` : (fichier, protégé), ou None. `entrees` : voir `poser_entrees`."""
    try:
        poser_fichiers(source, pivot, dossier, prefixe, pdf, entrees)
    except OSError as e:
        erreur(f"export incomplet, fichier ouvert ou dossier inaccessible ? Relancer ensuite. ({e})")


def poser_fichiers(source, pivot, dossier, prefixe, pdf, entrees):
    anciens = fichiers_poses(dossier, pivot["id"])
    precedent = next(reversed(donnees_du_cours(dossier, pivot["id"]).values()), {"fichiers": {}})["fichiers"]
    version, fichiers = pivot["etat"]["version"], {}
    if pdf:
        nom = nom_fichier(prefixe, "pdf", ".pdf", provisoire=version == "provisoire")
        if pdf[0] != dossier / nom:
            copier(pdf[0], dossier / nom)
        fichiers["pdf"] = {"nom": nom, "version": version, "protege": pdf[1]}
    cartes, raison = preparer(source, pivot)
    if cartes:
        nom = nom_fichier(prefixe, "cartes", ".md")
        ecrire(dossier / nom, cartes)
        fichiers["cartes"] = {"nom": nom, "version": version}
    else:
        print(f"Pas de fichier pour les cartes : {raison}.")
    fichiers |= poser_entrees(source, pivot["fichiers"], dossier, prefixe, **entrees)
    for image in (images := images_du_pivot(pivot)):
        if (source / image).exists():
            copier(source / image, dossier / image)
    if images:
        fichiers["images"] = "images/"
    if logo := pivot["fichiers"].get("image_de_l_organisme"):
        fichiers["image_de_l_organisme"] = logo
    # L'audio exporté peut être le dernier qui reste : il ne part que si un autre vient d'être posé.
    audio = precedent.get("audio", {})
    if not fichiers.get("audio", {}).get("nom") and audio.get("nom") and (dossier / audio["nom"]).exists():
        fichiers["audio"] = audio

    donnees = dossier / nom_fichier(prefixe, "donnees", ".json")
    ecrire_json(donnees, {**pivot, "fichiers": fichiers})
    nouveaux = {donnees, *(dossier / n for n in noms_listes(fichiers) + images)}
    if ouverts := retirer(anciens - nouveaux):
        # Gardés dans la liste, pour partir au prochain export.
        ecrire_json(donnees, {**pivot, "fichiers": {**fichiers, "a_retirer": [{"nom": f.name} for f in ouverts]}})


def retirer(anciens):
    """Rend ceux qu'un autre programme tient ouverts."""
    ouverts = []
    for ancien in sorted(anciens):
        try:
            ancien.unlink(missing_ok=True)
        except OSError:
            print(f"Ancien fichier ouvert ailleurs, pas retiré : {ancien}. Le fermer, puis relancer.")
            ouverts.append(ancien)
    return ouverts
