"""L'assemblage des lots rédigés : les trois Markdown, fiche-technique.json et pivot.json."""

from cours.corrections import TYPES, a_lever, ecarts_de_source, maintenus
from cours.fiche_technique import ecrire_fiche
from mise_en_forme.entete_des_fichiers import entete
from phase2b.pivot.assembler_pivot import ecrire_pivot
from redaction.tableau import tableau_corrections
from socle.console import erreur
from socle.fichiers import ecrire
from texte_de_travail.marques_du_texte import LEGENDE_DOUTE, LEGENDE_ECART, remplacer_marques
from texte_de_travail.profil_de_regles import profil_du_cours


def legende(c, redige):
    """Explique seulement les marques qui servent dans ce texte."""
    lignes, legendes = [], profil_du_cours(c.infos).legendes
    # Sans image de diapo, la distinction oral / diapo n'a pas de sens.
    if any(d.get("image") for d in c.diapos):
        lignes.append(legendes["oral"])
    if "**" in redige:
        lignes.append(legendes["valeur"])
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
    raison = ecrire_pivot(c)
    print("Écrits :", ", ".join([*documents, "fiche-technique.json"] + ["pivot.json"] * (not raison)))
    if raison:
        print(f"pivot.json pas écrit : {raison}. Corriger, puis relancer l'assemblage.")
