"""La mention de relecture humaine, écrite dans les fichiers et le PDF."""

from socle.horodatages_affiches import date_fr


def relecture_humaine(infos):
    """Ce qu'une personne a écouté et relu, d'après 2c-ecouter-cours.py reprendre."""
    r = infos.get("relecture_humaine")
    if not r:
        return "Pas de relecture humaine"
    partielle = r["ecoutees"] < r["total"]
    par = f", par {r['par']}" if r.get("par") else ""
    unite = r["unite"] + ("s" if r["ecoutees"] > 1 else "")
    etendue = f" : {r['ecoutees']} {unite} sur {r['total']}" if partielle else ""
    return (
        f"Relecture humaine{' partielle' if partielle else ''} du texte rédigé{par}, le {date_fr(r['date'])}{etendue}"
    )
