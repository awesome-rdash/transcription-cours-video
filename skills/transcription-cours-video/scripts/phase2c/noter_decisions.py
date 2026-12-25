"""Les points à trancher : les lister, noter les décisions de la personne."""

import json

from mise_en_forme.justification_des_points import justifier
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import ecrire, lire_jsonl
from socle.horodatages_affiches import hms
from texte_de_travail.corrections_jsonl import a_lever


def lister_points(points):
    for n, x in enumerate(points, 1):
        nature = "Doute" if x["type"] == "doute" else "Écart"
        sujet = x.get("sujet") or "autre"
        print(f"{n}. [{hms(x['t'])}] {nature} ({sujet}) : entendu « {x['origine']} ». {justifier(x)}")
    print(f"{len(points)} point(s) à trancher.")


def lever(c, decisions):
    """Note les décisions dans les fichiers de corrections. Rend le nombre de points encore ouverts."""
    ouverts = a_lever(c)
    for numero, decision in decisions.items():
        if not (numero.isdigit() and 1 <= int(numero) <= len(ouverts)) or not str(decision).strip():
            erreur(f"point {numero} inconnu ou décision vide : rien n'est noté.")

    def cle(correction):
        return json.dumps(correction, sort_keys=True)

    choisis = {cle(ouverts[int(n) - 1]): str(d).strip() for n, d in decisions.items()}
    for f in c.morceaux("corrections.jsonl"):
        lignes = lire_jsonl(f)
        if any(cle(x) in choisis for x in lignes):
            lignes = [{**x, "decision": choisis[cle(x)]} if cle(x) in choisis else x for x in lignes]
            ecrire(f, "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes))
    return len(ouverts) - len(choisis)
