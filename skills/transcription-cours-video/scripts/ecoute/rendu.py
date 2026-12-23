"""Un bloc de texte rédigé, mis en forme pour la page d'écoute."""

from pdf.contenu import rendre
from redaction.marques import DOUTE


def en_html(c, texte):
    """Même rendu que le PDF. Une marque ⚠ devient un repère cliquable."""
    html = rendre(texte, c.dossier, "ecoute")[0]
    return DOUTE.sub(r'<button type="button" class="a-verifier">⚠ à vérifier, \1</button>', html)
