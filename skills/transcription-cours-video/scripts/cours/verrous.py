"""Ce qui bloque : un contenu pas vérifié avant la rédaction, des retours d'écoute pas reportés avant le PDF."""

from pathlib import Path

from cours.registre import REGISTRE, cours_tires
from socle.console import erreur
from socle.fichiers import lire_json


def ecoute_en_attente(travail):
    etat = lire_json(Path(travail) / "ecoute.json", {})
    return bool(etat.get("blocs") or etat.get("reponses") or etat.get("notes"))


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
