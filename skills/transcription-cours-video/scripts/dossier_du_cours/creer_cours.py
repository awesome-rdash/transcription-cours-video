"""Créer le dossier d'un cours."""

from datetime import datetime
from pathlib import Path

from dossier_du_cours.arborescence_du_cours import perimetre_a_noter
from dossier_du_cours.chemins_du_cours import Chemins
from dossier_du_cours.fiche_du_cours import noter_reponses, refuser_fiche_fausse
from dossier_du_cours.niveau_de_relecture import NIVEAU_D_OFFICE
from dossier_du_cours.registre_des_cours import REGISTRE, identifiant, statut
from socle.chemins_du_skill import MAISON
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire_json, lire_json
from socle.nom_de_fichier_sur import slug

# Repris d'un cours à l'autre depuis reglages.json, pour ne pas les redemander.
REPRIS = ["realise_par", "organisme", "logo", "diplome", "annee_etude", "annee_universitaire", "semestre"]


def dossier_libre(base):
    """`base`, ou `base-2`, `base-3`... s'il existe déjà."""
    dossier, n = base, 2
    while dossier.exists():
        dossier, n = base.with_name(f"{base.name}-{n}"), n + 1
    return dossier


def creer(racine, infos):
    """Rend (dossier du cours, vrai s'il vient d'être créé)."""
    if not infos.get("titre"):
        erreur("il manque au moins « titre » dans les informations.")
    reglages = lire_json(MAISON / "reglages.json", {})
    infos = {**{k: reglages[k] for k in REPRIS if reglages.get(k)}, "niveau": NIVEAU_D_OFFICE, **infos}
    refuser_fiche_fausse(infos)
    infos["id"] = identifiant(infos)
    registre = lire_json(REGISTRE, {})
    if statut(infos["id"], registre) != "🔴":
        return Path(registre[infos["id"]]["dossier"]), False
    if perimetre := perimetre_a_noter(infos.get("perimetre")):
        infos["perimetre"] = perimetre
    infos.setdefault("modele", "large-v3-turbo")
    infos.setdefault("date_acces", datetime.now().astimezone().isoformat(timespec="minutes"))
    dossier = dossier_libre(Path(racine).expanduser().resolve() / (slug(infos["titre"], 80) or "cours"))
    chemins = Chemins(dossier)
    for d in (chemins.images, chemins.sources, chemins.travail):
        d.mkdir(parents=True)
    noter_reponses(dossier, infos)
    registre[infos["id"]] = {
        "titre": infos["titre"],
        "lien": infos.get("lien"),
        "dossier": str(dossier),
        "date": infos["date_acces"],
    }
    ecrire_json(REGISTRE, registre)
    return dossier, True
