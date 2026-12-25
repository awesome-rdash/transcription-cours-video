"""La ligne [NON TRANCHÉ] d'un point ouvert : ce qui a été entendu, puis ce qui s'y oppose et d'où cela vient.

Jamais le conseil, ni la relecture automatique : le générateur de cartes choisirait à la place de la personne.
"""

from socle.horodatages_affiches import hms

MARQUE = "[NON TRANCHÉ]"


def noter_point(point):
    sujet = une_ligne(point["sujet"]) or "point"
    morceaux = [f"{MARQUE} {sujet[0].upper()}{sujet[1:]} ({hms(point['t'])})"]
    if entendu := une_ligne(point["entendu"]):
        morceaux.append(f"Entendu : {entendu}" if "«" in entendu else f"Entendu : « {entendu} »")
    lignes = map(une_ligne, (point["justification"] or "").splitlines())
    morceaux += [x for x in lignes if x and not x.startswith("Relecture automatique")]
    morceaux += map(noter_source, point["sources"])
    if point["type"] == "doute":
        morceaux.append("Écoute incertaine")
    return " ".join(m if m.endswith(("?", "!")) else f"{m}." for m in morceaux)


def noter_source(source):
    page = f", {une_ligne(source['page'])}" if source.get("page") else ""
    apport = une_ligne(source.get("apport"))
    return f"Source : {une_ligne(source['titre'])}{page}" + (f" : {apport}" if apport else "")


def une_ligne(texte):
    return " ".join((texte or "").split()).rstrip(" .")
