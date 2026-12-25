"""Ce qui peut sortir de la machine, choisi champ par champ, pour pivot.json et fiche-technique.json."""

from pathlib import Path

from cours.corrections import maintenus, sources_citees
from mise_en_forme.personnes_du_cours import auteurs_support, intervenants
from socle.chemins import SKILL
from socle.fichiers import lire_json

# Choisis un par un : infos.json contient aussi des chemins de la machine et l'état de l'autorisation.
COURS = """id titre type numero date_video duree intervenants auteurs_support organisme diplome annee_etude
annee_universitaire semestre ue_numero ue_nom ressource lien date_acces realise_par partage manques
repartie_dans""".split()
EXTRAIT = "id titre lien date_video debut fin".split()
TRANSCRIPTION = "version_outil date logiciel modele langue materiel appareil duree_audio calcul_s mots".split()
REDACTION = "redaction_modele redaction_effort relecture_modele resume_modele relecture_humaine".split()
OUTIL = "outil version auteur licence depot".split()
SOURCE = "titre page lien apport".split()


def garder(donnees, champs):
    """Une information inconnue est absente, jamais vide."""
    return {c: donnees[c] for c in champs if donnees.get(c) not in (None, "", [])}


def source_publique(source):
    """Sans un lien qui n'est pas une adresse web : une source des réglages peut être un fichier de la machine."""
    s = garder(source, SOURCE)
    if not s.get("lien", "").startswith(("http://", "https://")):
        s.pop("lien", None)
    return s


def champs_publics(c):
    """Ce qui n'a pas encore eu lieu n'y est pas : une simple transcription n'a ni rédaction ni vérification."""
    corrections = c.corrections()
    types = [x["type"] for x in corrections]
    gens = {"intervenants": intervenants(c.infos), "auteurs_support": auteurs_support(c.infos)}
    cours = garder({**c.infos, **gens}, COURS)
    if extraits := c.infos.get("extraits"):
        cours["extraits"] = [garder(e, EXTRAIT) for e in extraits]
    if c.infos.get("fichier"):
        cours["fichier"] = Path(c.infos["fichier"]).name
    champs = {
        "outil": garder(lire_json(SKILL / "credits.json"), OUTIL),
        "cours": cours,
        "transcription": garder(c.transcription, TRANSCRIPTION),
        "redaction": garder(c.infos, REDACTION),
    }
    if any(f.exists() for f in c.morceaux("redige.md")):
        champs["verification"] = {
            "corrections": types.count("correction"),
            "doutes": types.count("doute"),
            "ecarts": types.count("ecart"),
            "doutes_maintenus": len(maintenus(corrections)),
            "sources": [source_publique({"titre": t, "lien": u}) for t, u in sources_citees(corrections).items()],
        }
    return {k: v for k, v in champs.items() if v}
