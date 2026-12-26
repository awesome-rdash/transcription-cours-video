"""La mention de relecture humaine, écrite dans les fichiers et le PDF."""

from socle.horodatages_affiches import date_fr


def etendue(relecture):
    """« 3 diapos sur 40 » pour une relecture partielle, vide si elle est complète."""
    ecoutees, total = relecture["ecoutees"], relecture["total"]
    return f"{ecoutees} {relecture['unite']}{'s' if ecoutees > 1 else ''} sur {total}" if ecoutees < total else ""


def relecture_humaine(infos):
    """Ce qu'une personne a écouté et relu, d'après 2c-ecouter-cours.py reprendre."""
    r = infos.get("relecture_humaine")
    if not r:
        return "Pas de relecture humaine"
    partie = etendue(r)
    par = f", par {r['par']}" if r.get("par") else ""
    date = f"le {date_fr(r['date'])}" + (f" : {partie}" if partie else "")
    return f"Relecture humaine{' partielle' if partie else ''} du texte rédigé{par}, {date}"
