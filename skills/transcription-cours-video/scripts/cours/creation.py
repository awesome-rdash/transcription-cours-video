"""Créer le dossier d'un cours et compléter ses informations."""

from datetime import datetime
from pathlib import Path

from cours.dossier import dossier_des_regles, fiche_du_cours
from cours.registre import REGISTRE, identifiant, statut
from dossier_du_cours.exports_voulus import noter_exports
from dossier_du_cours.niveau_de_relecture import niveau_du_cours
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
    dossier_des_regles(infos)  # refuse un profil inconnu avant de créer quoi que ce soit, et un niveau de même
    infos["niveau"] = niveau_du_cours(infos)
    infos["id"] = identifiant(infos)
    registre = lire_json(REGISTRE, {})
    if statut(infos["id"], registre) != "🔴":
        return Path(registre[infos["id"]]["dossier"]), False
    infos.setdefault("modele", "large-v3-turbo")
    infos.setdefault("date_acces", datetime.now().astimezone().isoformat(timespec="minutes"))
    dossier = dossier_libre(Path(racine).expanduser().resolve() / (slug(infos["titre"], 80) or "cours"))
    (dossier / "images").mkdir(parents=True)
    noter_reponses(dossier, infos)
    registre[infos["id"]] = {
        "titre": infos["titre"],
        "lien": infos.get("lien"),
        "dossier": str(dossier),
        "date": infos["date_acces"],
    }
    ecrire_json(REGISTRE, registre)
    return dossier, True


def noter_reponses(dossier, infos):
    """Ce qui concerne les exports va à part, recopié sans être regardé : les autres phases n'en savent rien."""
    if exports := infos.pop("exports", None):
        noter_exports(dossier, **exports)
    fiche = Path(dossier) / "travail" / "infos.json"
    # Sa date dit quand le cours a changé : choisir un export ne doit pas faire refaire l'assemblage.
    if infos != lire_json(fiche):
        ecrire_json(fiche, infos)


def completer(dossier, ajouts):
    """Vrai si un pivot existe et ne dit plus la même chose que les informations."""
    infos = {**lire_json(fiche_du_cours(dossier)), **ajouts}
    dossier_des_regles(infos)
    niveau_du_cours(infos)
    noter_reponses(dossier, infos)
    return bool(ajouts.keys() - {"exports"}) and (Path(dossier) / "pivot.json").exists()


def prevoir_ecoute(dossier):
    """Demander à tout écouter, c'est le niveau 2 au moins. Vrai si le cours vient d'y passer."""
    monte = niveau_du_cours(lire_json(fiche_du_cours(dossier))) < 2
    if monte:
        completer(dossier, {"niveau": 2})
    return monte
