"""Un bloc de texte rédigé, mis en forme pour la page d'écoute."""

from mise_en_forme.markdown_en_html import rendre
from mise_en_forme.mots_des_encadres import ENCADRES
from texte_de_travail.marques_du_texte import DOUTE


def en_html(c, texte):
    """Même rendu que le PDF. Une marque ⚠ devient un repère cliquable."""
    html = rendre(texte, c.dossier, "ecoute", ENCADRES)[0]
    return DOUTE.sub(r'<button type="button" class="a-verifier">⚠ à vérifier, \1</button>', html)
