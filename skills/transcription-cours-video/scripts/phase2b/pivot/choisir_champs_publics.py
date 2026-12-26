"""Ce qui peut sortir de la machine, choisi champ par champ, pour pivot.json."""

from pathlib import Path

from dossier_du_cours.arborescence_du_cours import place_du_cours
from mise_en_forme.personnes_du_cours import auteurs_support, intervenants
from socle.chemins_du_skill import SKILL
from socle.fichiers_de_donnees import lire_json
from texte_de_travail.calculer_duree_du_cours import duree_du_cours
from texte_de_travail.corrections_jsonl import maintenus, sources_citees

# Choisis un par un : la fiche contient aussi des chemins de la machine et l'état de l'autorisation.
COURS = """id titre type numero date_video duree duree_du_cours intervenants auteurs_support organisme diplome
annee_etude annee_universitaire semestre ue_numero ue_nom ressource lien date_acces realise_par partage manques
repartie_dans perimetre arborescence""".split()
EXTRAIT = "id titre lien date_video debut fin".split()
TRANSCRIPTION = "version_outil date logiciel modele langue materiel appareil duree_audio calcul_s mots".split()
REDACTION = "redaction_modele redaction_effort relecture_modele resume_modele relecture_humaine".split()
OUTIL = "outil version auteur licence depot".split()
SOURCE = "titre page lien apport".split()
SOURCE_CONSULTEE = "titre origine points_cherches points_trouves".split()


def garder(donnees, champs):
    """Une information inconnue est absente, jamais vide."""
    return {c: donnees[c] for c in champs if donnees.get(c) not in (None, "", [])}


def source_publique(source):
    """Sans un lien qui n'est pas une adresse web : une source des réglages peut être un fichier de la machine."""
    s = garder(source, SOURCE)
    if not s.get("lien", "").startswith(("http://", "https://")):
        s.pop("lien", None)
    return s


def sources_consultees(c):
    """Fichier absent : la clé aussi, pour ne pas confondre « pas noté » et « aucune source ouverte »."""
    consultees = lire_json(c.chemins.sources_consultees)
    return {} if consultees is None else {"sources_consultees": [garder(s, SOURCE_CONSULTEE) for s in consultees]}


def champs_publics(c):
    corrections = c.corrections()
    types = [x["type"] for x in corrections]
    gens = {"intervenants": intervenants(c.infos), "auteurs_support": auteurs_support(c.infos)}
    calcules = {**gens, **place_du_cours(c.infos), "duree_du_cours": duree_du_cours(c)}
    cours = garder({**c.infos, **calcules}, COURS)
    if extraits := c.infos.get("extraits"):
        cours["extraits"] = [garder(e, EXTRAIT) for e in extraits]
    if c.infos.get("fichier"):
        cours["fichier"] = Path(c.infos["fichier"]).name
    return {
        "outil": garder(lire_json(SKILL / "credits.json"), OUTIL),
        "cours": cours,
        "transcription": garder(c.transcription, TRANSCRIPTION),
        "redaction": garder(c.infos, REDACTION),
        "verification": {
            "corrections": types.count("correction"),
            "doutes": types.count("doute"),
            "ecarts": types.count("ecart"),
            "doutes_maintenus": len(maintenus(corrections)),
            "sources": [source_publique({"titre": t, "lien": u}) for t, u in sources_citees(corrections).items()],
            **sources_consultees(c),
        },
    }
