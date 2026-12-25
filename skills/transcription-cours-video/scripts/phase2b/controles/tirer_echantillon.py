"""Des passages au hasard, à retrouver dans le texte rédigé."""

import random
import re

from socle.horodatages_affiches import hms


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
