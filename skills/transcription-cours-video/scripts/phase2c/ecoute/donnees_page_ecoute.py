"""Ce que la page d'écoute affiche : diapos, textes, points à trancher, paroles."""

from phase2c.ecoute.etat_ecoute_json import lire_etat, numero, vue
from texte_de_travail.blocs_modifiables import blocs_par_diapo
from texte_de_travail.corrections_jsonl import a_lever
from texte_de_travail.passages_par_diapo import diapo_au_moment


def donnees(c, doutes=False):
    etat, points = lire_etat(c), a_lever(c)
    rangement, diapos = blocs_par_diapo(c), []
    for d, segments in c.parties:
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
                    if diapo_au_moment(c.diapos, x["t"]) is d
                ],
                "segments": [[s["debut"], s["fin"], s["texte"]] for s in segments],
            }
        )
    return {"titre": c.infos.get("titre"), "doutes": doutes, "position": etat["position"], "diapos": diapos}
