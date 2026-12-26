"""fiche-technique.json : comment et quand le texte a été produit, pour un autre programme (un site, par exemple)."""

from datetime import datetime
from pathlib import Path

from cours.corrections import maintenus, sources_citees
from cours.dossier import Cours
from cours.duree import duree_du_cours
from cours.personnes import auteurs_support, intervenants
from socle.chemins import SKILL
from socle.fichiers import ecrire_json, lire_json

# Choisis un par un : infos.json contient aussi des chemins de la machine et l'état de l'autorisation.
COURS = """id titre type numero date_video duree intervenants auteurs_support organisme diplome annee_etude
annee_universitaire semestre ue_numero ue_nom ressource lien date_acces realise_par partage manques
repartie_dans""".split()
EXTRAIT = "id titre lien date_video debut fin".split()
TRANSCRIPTION = "version_outil date logiciel modele langue materiel appareil duree_audio calcul_s mots".split()
REDACTION = "redaction_modele redaction_effort relecture_modele resume_modele relecture_humaine".split()
OUTIL = "outil version auteur licence depot".split()


def garder(donnees, champs):
    """Une information inconnue est absente, jamais vide."""
    return {c: donnees[c] for c in champs if donnees.get(c) not in (None, "", [])}


def fiche_technique(c):
    """Ce qui n'a pas encore eu lieu n'y est pas : une simple transcription n'a ni rédaction ni vérification."""
    corrections = c.corrections()
    types = [x["type"] for x in corrections]
    gens = {"intervenants": intervenants(c.infos), "auteurs_support": auteurs_support(c.infos)}
    cours = garder({**c.infos, **gens, "duree": duree_du_cours(c)}, COURS)
    if extraits := c.infos.get("extraits"):
        cours["extraits"] = [garder(e, EXTRAIT) for e in extraits]
    if c.infos.get("fichier"):
        cours["fichier"] = Path(c.infos["fichier"]).name
    fiche = {
        "date": datetime.now().astimezone().isoformat(timespec="minutes"),
        "outil": garder(lire_json(SKILL / "credits.json"), OUTIL),
        "cours": cours,
        "transcription": garder(c.transcription, TRANSCRIPTION),
        "redaction": garder(c.infos, REDACTION),
    }
    if any(f.exists() for f in c.morceaux("redige.md")):
        fiche["verification"] = {
            "corrections": types.count("correction"),
            "doutes": types.count("doute"),
            "ecarts": types.count("ecart"),
            "doutes_maintenus": len(maintenus(corrections)),
            "sources": [
                garder({"titre": t, "lien": u}, ["titre", "lien"]) for t, u in sources_citees(corrections).items()
            ],
        }
    return {k: v for k, v in fiche.items() if v}


def ecrire_fiche(dossier):
    """À la fin de la transcription, puis à chaque assemblage."""
    ecrire_json(Path(dossier) / "fiche-technique.json", fiche_technique(Cours(dossier)))


def actualiser_fiche(dossier):
    """Une information corrigée après coup ne change ni la date ni la version qui ont produit le texte."""
    chemin = Path(dossier) / "fiche-technique.json"
    if ancienne := lire_json(chemin):
        ecrire_json(chemin, {**fiche_technique(Cours(dossier)), "date": ancienne["date"], "outil": ancienne["outil"]})
