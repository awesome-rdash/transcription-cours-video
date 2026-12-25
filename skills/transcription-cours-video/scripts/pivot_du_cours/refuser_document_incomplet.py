"""Refus avant un PDF ou une livraison : ce que le pivot dit encore à faire."""

from socle.console import erreur

# Écrit par l'assemblage dans `etat.raisons`, reconnu ici.
RETOURS_EN_ATTENTE = "retours de la page d'écoute pas reportés"


def refuser_retours_en_attente(pivot):
    """Ce que la personne a écrit dans la page d'écoute ne doit pas manquer dans la version finale."""
    if RETOURS_EN_ATTENTE in pivot["etat"]["raisons"]:
        erreur(
            "des corrections de la page d'écoute ne sont pas reportées : les reporter par la commande « reprendre », "
            "puis relancer l'assemblage."
        )


def refuser_points_ouverts(pivot):
    if points := pivot["etat"]["points_ouverts"]:
        erreur(
            f"{points} doute(s) ou écart(s) à trancher avant le PDF : les lister, les faire trancher, "
            "puis relancer l'assemblage."
        )
