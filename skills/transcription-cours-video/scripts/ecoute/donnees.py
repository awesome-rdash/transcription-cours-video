"""Ce que la page d'écoute affiche : diapos, textes, points à trancher, paroles."""

from cours.corrections import a_lever
from ecoute.etat import lire_etat, numero, vue
from texte_de_travail.blocs_modifiables import blocs_par_diapo


def donnees(c, doutes=False):
    etat, points = lire_etat(c), a_lever(c)
    rangement, diapos = blocs_par_diapo(c), []
    for i, (d, segments) in enumerate(c.parties):
        fin = c.diapos[i + 1]["debut"] if i + 1 < len(c.diapos) else float("inf")
        debut = d["debut"] if i else 0
        titres, blocs = rangement[d["n"]]
        diapos.append(
            {
                "n": d["n"],
                "titre": d.get("titre") or "Diapo sans titre",
                "debut": d["debut"],
                "image": d.get("image"),
                "parties": titres,
                "blocs": [vue(c, etat, *b) for b in blocs],
                "note": etat["notes"].get(str(d["n"]), ""),
                "ecoutee": d["n"] in etat["ecoutees"],
                "points": [
                    {
                        **{
                            k: x.get(k) or ""
                            for k in ("t", "type", "sujet", "origine", "justification", "recommandation")
                        },
                        "sources": x.get("sources") or [],
                        "id": numero(x),
                        "reponse": etat["reponses"].get(numero(x), ""),
                    }
                    for x in points
                    if debut <= x["t"] < fin
                ],
                "segments": [[s["debut"], s["fin"], s["texte"]] for s in segments],
            }
        )
    return {"titre": c.infos.get("titre"), "doutes": doutes, "position": etat["position"], "diapos": diapos}
