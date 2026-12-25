"""Garder dans sources/ les fichiers reçus, tels quels : l'export les reprend. Jamais d'écrasement."""

import filecmp
from pathlib import Path

from socle.fichiers_de_donnees import copier, lier


def deja_la(fichier, dossier):
    """Le fichier de ce dossier qui a le même contenu, quel que soit son nom, ou None."""
    presents = (f for f in sorted(dossier.glob("*")) if f.is_file())
    return next((f for f in presents if filecmp.cmp(f, fichier, shallow=False)), None)


def nom_libre(cible):
    """« nom.pdf », ou « nom (2).pdf » si un autre fichier porte déjà ce nom."""
    libre, n = cible, 2
    while libre.exists():
        libre, n = cible.with_name(f"{cible.stem} ({n}){cible.suffix}"), n + 1
    return libre


def garder_original(fichier, dossier, nom=None):
    """Un lien physique, ou une copie sur un autre disque. Rend où il est gardé, ou None si c'est impossible."""
    fichier = Path(fichier)
    if garde := deja_la(fichier, dossier):
        return garde
    cible = nom_libre(dossier / (nom or fichier.name))
    try:
        if not lier(fichier, cible):
            copier(fichier, cible)
    except OSError as e:  # un chemin trop long, le plus souvent : le cours se fait quand même
        print(f"Fichier d'origine pas gardé, {fichier.name} : {e.strerror or e}. L'export ne l'aura pas.")
        return None
    return cible


def garder_support(chemins, fichier, original=None):
    """Rend le nom sous lequel les diapos le citent. Lu d'abord comme document, il ne reste pas en double.

    `original` : la présentation dont ce PDF est la conversion. Les pages citées sont celles du PDF, donc c'est lui le
    support ; la présentation reste, parmi les documents."""
    if original and original != fichier:
        converti = chemins.support / fichier.name
        # Deux conversions du même fichier diffèrent d'une date : garder la première.
        if deja_la(original, chemins.documents) and converti.exists():
            return converti.name
        garder_document(chemins, original)
    garde = garder_original(fichier, chemins.support)
    if garde and (double := deja_la(garde, chemins.documents)):
        double.unlink()
    return garde.name if garde else Path(fichier).name


def garder_document(chemins, fichier):
    if not deja_la(fichier, chemins.support):
        garder_original(fichier, chemins.documents)
