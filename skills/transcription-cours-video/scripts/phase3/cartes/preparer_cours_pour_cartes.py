"""Le fichier des cartes d'un cours, composé puis contrôlé, ou la raison de ne pas l'écrire."""

from phase3.cartes.composer_cours_pour_cartes import cours_pour_cartes
from phase3.cartes.controler_cours_pour_cartes import controler
from phase3.cartes.trouver_support_pdf import trouver_support


def preparer(source, pivot):
    """Rend (contenu, None), ou (None, raison). Un fichier faux serait pire que pas de fichier."""
    support, pages, raison = trouver_support(source, pivot)
    if raison:
        return None, raison
    contenu = cours_pour_cartes(pivot, support.name, pages)
    defauts = controler(contenu, pivot, pages)
    return (None, " ; ".join(defauts[:5])) if defauts else (contenu, None)
