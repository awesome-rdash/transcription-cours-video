"""Créer le dossier d'un cours et compléter ses informations."""

from datetime import datetime
from pathlib import Path

from cours.dossier import dossier_des_regles, fiche_du_cours
from cours.fiche_technique import actualiser_fiche
from cours.registre import REGISTRE, identifiant, statut
from socle.chemins import MAISON
from socle.console import erreur
from socle.fichiers import ecrire_json, lire_json
from socle.noms import slug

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
    infos = {**{k: reglages[k] for k in REPRIS if reglages.get(k)}, **infos}
    dossier_des_regles(infos)  # refuse un profil inconnu avant de créer quoi que ce soit
    infos["id"] = identifiant(infos)
    registre = lire_json(REGISTRE, {})
    if statut(infos["id"], registre) != "🔴":
        return Path(registre[infos["id"]]["dossier"]), False
    infos.setdefault("modele", "large-v3-turbo")
    infos.setdefault("sources_externes", False)
    infos.setdefault("date_acces", datetime.now().astimezone().isoformat(timespec="minutes"))
    dossier = dossier_libre(Path(racine).expanduser().resolve() / (slug(infos["titre"], 80) or "cours"))
    (dossier / "images").mkdir(parents=True)
    ecrire_json(dossier / "travail" / "infos.json", infos)
    registre[infos["id"]] = {
        "titre": infos["titre"],
        "lien": infos.get("lien"),
        "dossier": str(dossier),
        "date": infos["date_acces"],
    }
    ecrire_json(REGISTRE, registre)
    return dossier, True


def completer(dossier, ajouts):
    fiche = fiche_du_cours(dossier)
    infos = {**lire_json(fiche), **ajouts}
    dossier_des_regles(infos)
    ecrire_json(fiche, infos)
    actualiser_fiche(dossier)
