"""fiche.json : l'identité d'un cours, ses droits, ses réglages et son avancement. La lire, la compléter."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours
from dossier_du_cours.dossier_des_regles import dossier_des_regles
from dossier_du_cours.exports_voulus import noter_exports
from dossier_du_cours.niveau_de_relecture import niveau_du_cours
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire_json, lire_json


def lire_fiche(dossier):
    infos = lire_json(chemins_du_cours(dossier).fiche)
    if infos is None:
        erreur(f"{dossier} n'est pas un dossier de cours : indiquer un cours déjà créé, ou le créer d'abord.")
    return infos


def refuser_fiche_fausse(infos):
    """Avant toute écriture : une valeur fausse ne se verrait que des étapes plus loin."""
    dossier_des_regles(infos)
    niveau_du_cours(infos)
    for champ in ("intervenants", "auteurs_support"):
        gens = infos.get(champ) or []
        if not isinstance(gens, list) or not all(isinstance(p, dict) and "nom" in p for p in gens):
            erreur(f'« {champ} » : une liste est attendue, [{{"nom": "…", "statut": "…"}}].')


def noter_reponses(dossier, infos):
    """Ce qui concerne les exports va à part, recopié sans être regardé : les autres phases n'en savent rien."""
    if exports := infos.pop("exports", None):
        noter_exports(dossier, **exports)
    fiche = chemins_du_cours(dossier).fiche
    # Sa date dit quand le cours a changé : choisir un export ne doit pas faire refaire l'assemblage.
    if infos != lire_json(fiche):
        ecrire_json(fiche, infos)


def completer(dossier, ajouts):
    """Vrai si un pivot existe et ne dit plus la même chose que la fiche."""
    infos = {**lire_fiche(dossier), **ajouts}
    refuser_fiche_fausse(infos)
    noter_reponses(dossier, infos)
    return bool(ajouts.keys() - {"exports"}) and chemins_du_cours(dossier).pivot.exists()


def prevoir_ecoute(dossier):
    """Demander à tout écouter, c'est le niveau 2 au moins. Vrai si le cours vient d'y passer."""
    monte = niveau_du_cours(lire_fiche(dossier)) < 2
    if monte:
        completer(dossier, {"niveau": 2})
    return monte
