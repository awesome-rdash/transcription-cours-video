"""Les Markdown d'un cours, faits du pivot seul. La transcription brute existe déjà : elle est copiée telle quelle."""

from mise_en_forme.entete_des_fichiers import entete
from phase3.markdown.composer_cours_redige import cours_redige
from phase3.markdown.tableau_des_corrections import tableau_corrections


def fichiers_markdown(pivot):
    """{clé du type d'export: contenu}."""
    infos = {**pivot["cours"], **pivot["redaction"]}
    documents = {
        "texte": ("Texte rédigé", cours_redige(pivot)),
        "corrections": ("Corrections", tableau_corrections(pivot["corrections"])),
        "resume": ("Résumé", pivot["resume"]),
    }
    return {
        cle: entete(infos, pivot["transcription"], nature, pivot["etat"]["raisons"]) + contenu
        for cle, (nature, contenu) in documents.items()
    }
