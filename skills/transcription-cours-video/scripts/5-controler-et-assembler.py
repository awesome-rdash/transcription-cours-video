"""Contrôle les lots rédigés et les réunit.

5-controler-et-assembler.py controler   <cours>            diapos, liens, marques, chiffres
5-controler-et-assembler.py assembler   <cours>            texte-redige.md, resume.md, corrections.md
5-controler-et-assembler.py echantillon <cours> [--n 10]   passages au hasard, à retrouver dans le texte rédigé
"""

import argparse
import random
import re
import sys

from commun import hms
from redaction import Cours, assembler, controler


def echantillon(c, n, graine):
    """Passages au hasard, avec leur contexte et le lot où les retrouver."""
    longs = [i for i, s in enumerate(c.segments) if len(s["texte"].split()) >= 12]
    choisis = sorted(random.Random(graine).sample(longs, min(n, len(longs))))
    lot_de = {}
    for f in c.lots:
        for numero in re.findall(r"^## diapo (\d+) ", f.read_text(encoding="utf-8"), re.M):
            lot_de[int(numero)] = f.stem
    diapo_de = {id(s): d["n"] for d, segs in c.parties for s in segs}
    for k, i in enumerate(choisis, 1):
        s = c.segments[i]
        numero = diapo_de[id(s)]
        contexte = " ".join(x["texte"] for x in c.segments[max(i - 1, 0) : i + 2])
        print(f"{k}. [{hms(s['debut'])}] diapo {numero}, travail/lots/{lot_de.get(numero, '??')}.redige.md")
        print(f"   passage : {s['texte']}")
        print(f"   contexte : {contexte}\n")


def main():
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["controler", "assembler", "echantillon"])
    analyseur.add_argument("dossier")
    analyseur.add_argument("--n", type=int, default=10)
    analyseur.add_argument("--graine", type=int)
    args = analyseur.parse_args()

    c = Cours(args.dossier)
    if args.action == "controler":
        sys.exit(0 if controler(c) else 1)
    elif args.action == "assembler":
        assembler(c)
    else:
        echantillon(c, args.n, args.graine)


if __name__ == "__main__":
    main()
