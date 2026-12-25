"""Le niveau de relecture choisi pour un cours. Les passes de chaque niveau sont dans etapes/5-relire.md."""

from socle.console import erreur

NIVEAU_D_OFFICE = 3  # celui d'un cours créé sans réponse à cette question


def niveau_du_cours(infos):
    niveau = infos.get("niveau")
    if type(niveau) is not int or niveau not in (1, 2, 3):  # True vaut 1 en Python
        erreur(f"niveau de relecture inconnu : « {niveau} ». Niveaux possibles : 1, 2 ou 3.")
    return niveau
