"""Refus avant la rédaction : une vidéo dont personne n'a vérifié le contenu."""

from cours.registre import REGISTRE, cours_tires
from socle.console import erreur
from socle.fichiers import lire_json


def refuser_contenu_non_verifie(infos):
    """Le titre affiché peut être celui d'un autre cours : rédiger sans le savoir donne un document faux."""
    registre = lire_json(REGISTRE, {})
    if tires := cours_tires(infos, registre):
        dossiers = ", ".join(registre[i]["dossier"] for i in tires)
        erreur(f"vidéo répartie : ce sont les cours qui en sont tirés qu'il faut rédiger : {dossiers}")
    if not infos.get("contenu_verifie"):
        erreur(
            "contenu de la vidéo pas vérifié, son titre peut être celui d'un autre cours : "
            "suivre « Vérifier le contenu » à l'étape 3."
        )
