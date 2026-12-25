"""L'assemblage des lots rédigés : texte-redige.md, resume.md, corrections.md et fiche-technique.json."""

from cours.corrections import TYPES, a_lever, ecarts_de_source, maintenus
from cours.fiche_technique import ecrire_fiche
from mise_en_forme.entete_des_fichiers import entete
from redaction.tableau import tableau_corrections
from socle.console import erreur
from socle.fichiers import ecrire
from texte_de_travail.marques_du_texte import remplacer_marques

LEGENDE_ORAL = (
    "🗣 : la suite du paragraphe ou de la puce n'est dite qu'à l'oral. Sans marque : figure aussi sur la diapo."
)
LEGENDE_VALEUR = (
    "Gras et encadrés Attention ou Important : mise en valeur faite à la rédaction. "
    "À savoir, Pas à savoir : dit par l'intervenant."
)
LEGENDE_DOUTE = "Encadré Doute, ou ❓ dans le résumé : point resté incertain, à vérifier avant de s'en servir."
LEGENDE_ECART = (
    "Encadré Écart : ne vient pas du cours. Compare l'oral à une source consultée, et dit ce qui a été retenu."
)


def legende(c, redige):
    """Explique seulement les marques qui servent dans ce texte."""
    lignes = []
    # Sans image de diapo, la distinction oral / diapo n'a pas de sens.
    if any(d.get("image") for d in c.diapos):
        lignes.append(LEGENDE_ORAL)
    if "**" in redige:
        lignes.append(LEGENDE_VALEUR)
    if a_lever(c):
        lignes.append("⚠ : à vérifier dans la vidéo.")
    if maintenus(c.corrections()):
        lignes.append(LEGENDE_DOUTE)
    if ecarts_de_source(c.corrections()):
        lignes.append(LEGENDE_ECART)
    return "".join(f"{x}\n\n" for x in lignes)


def assembler(c):
    """Réunit les lots rédigés, et note comment ils ont été produits."""
    manquants = [f.name for s in ("redige.md", "resume.md") for f in c.morceaux(s) if not f.exists()]
    if manquants or not c.lots:
        resume = " Le résumé s'écrit après la relecture (étape 5c)." if any("resume" in m for m in manquants) else ""
        erreur("il manque : " + (", ".join(manquants) or "les lots") + "." + resume)
    corrections = c.corrections()
    for x in corrections:
        if x.get("type") not in TYPES:
            erreur(f"type de correction inconnu : {x}")
    try:
        redige = remplacer_marques(c.assemble("redige.md"), c.diapos)
    except ValueError as e:
        erreur(str(e))
    documents = {
        "texte-redige.md": ("Texte rédigé", legende(c, redige) + redige),
        "resume.md": ("Résumé", c.assemble("resume.md")),
        "corrections.md": ("Corrections", tableau_corrections(corrections)),
    }
    for nom, (nature, contenu) in documents.items():
        ecrire(c.dossier / nom, entete(c.infos, c.transcription, nature) + contenu)
    ecrire_fiche(c.dossier)
    print("Écrits :", ", ".join([*documents, "fiche-technique.json"]))
