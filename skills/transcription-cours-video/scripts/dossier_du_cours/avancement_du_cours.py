"""Ce qui est déjà commencé dans un cours, pour les étapes d'avant : elles ne lisent pas le travail des suivantes."""

from dossier_du_cours.chemins_du_cours import chemins_du_cours


def transcription_commencee(dossier):
    c = chemins_du_cours(dossier)
    return c.segments.exists() or c.transcription.exists()


def redaction_commencee(dossier):
    return any(chemins_du_cours(dossier).lots.glob("*.redige.md"))
