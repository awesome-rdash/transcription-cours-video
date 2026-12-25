"""Refus d'un export voulu définitif : ce que le pivot dit encore à faire."""

from socle.console_du_script import erreur


def refuser_provisoire(pivot):
    if raisons := pivot["etat"]["raisons"]:
        erreur(
            f"ce cours est encore provisoire ({' ; '.join(raisons)}) : finir ce qui reste, relancer l'assemblage, "
            "ou l'exporter sans demander la version définitive."
        )
