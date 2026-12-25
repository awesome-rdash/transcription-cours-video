"""Refus : avant la rédaction, un contenu pas vérifié ; avant le PDF et la livraison, un oubli."""

from pathlib import Path

from cours.registre import REGISTRE, cours_tires
from socle.console import erreur
from socle.fichiers import lire_json


def ecoute_en_attente(travail):
    etat = lire_json(Path(travail) / "ecoute.json", {})
    return bool(etat.get("blocs") or etat.get("reponses") or etat.get("notes"))


def refuser_ecoute_en_attente(travail):
    """Ce que la personne a écrit dans la page d'écoute ne doit pas manquer dans la version finale."""
    if ecoute_en_attente(travail):
        erreur(
            "des corrections de la page d'écoute ne sont pas reportées : les reporter par la commande « reprendre »."
        )


def refuser_sans_relecture(infos):
    """La relecture complète est toujours due ; si elle n'a pas pu se faire, le document doit le dire."""
    if not infos.get("relecture_modele"):
        erreur(
            "relecture complète par Opus pas notée (étape 5a). Une fois faite, remplir « relecture_modele » en "
            "complétant les informations du cours. Opus indisponible : y écrire « aucune »."
        )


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
