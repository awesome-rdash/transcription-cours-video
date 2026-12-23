"""Doutes et écarts que la personne doit trancher avant le PDF.

6-trancher-doutes.py lister <cours>                              points numérotés
6-trancher-doutes.py noter  <cours> < {"1": "décision", ...}     note ses décisions
"""

import argparse
import json
import sys

from commun import ecrire, erreur, hms, lire_jsonl
from redaction import Cours, a_lever


def lister_points(points):
    for n, x in enumerate(points, 1):
        nature = "Doute" if x["type"] == "doute" else "Écart"
        sujet, justification = x.get("sujet") or "autre", x.get("justification") or ""
        print(f"{n}. [{hms(x['t'])}] {nature} ({sujet}) : entendu « {x['origine']} ». {justification}")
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


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["lister", "noter"])
    analyseur.add_argument("dossier")
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.action == "lister":
        lister_points(a_lever(c))
        return
    reste = lever(c, json.load(sys.stdin))
    print(f"Décisions notées. Reste {reste} point(s) à trancher.", end=" ")
    print("Mettre le texte rédigé en accord, puis relancer « controler ».")


if __name__ == "__main__":
    main()
