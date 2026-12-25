"""Ce que la page d'écoute affiche : diapos, textes, points à trancher, paroles."""

from cours.corrections import a_lever
from ecoute.blocs import morceaux
from ecoute.etat import lire_etat, numero, vue
from redaction.marques import MARQUE
from socle.console import erreur


def blocs_par_diapo(c, etat):
    """{diapo: ([titre de partie], [blocs])}, dans l'ordre du texte."""
    rangement = {d["n"]: ([], []) for d in c.diapos}
    diapo, titres = c.diapos[0]["n"], []
    for lot in c.lots:
        sous_diapo = False
        for rang, morceau in enumerate(morceaux(lot)):
            if m := MARQUE.fullmatch(morceau):
                diapo = int(m[1])
                if diapo not in rangement:
                    erreur(f"{lot.stem}.redige.md cite la diapo {diapo}, qui n'existe pas : lancer « controler ».")
                rangement[diapo][0].extend(titres)
                titres, sous_diapo = [], True
            elif rang % 2:
                titres.append(morceau.removeprefix("## "))
                sous_diapo = False
            elif morceau.strip() or sous_diapo:  # une diapo sans texte doit pouvoir en recevoir
                rangement[diapo][1].append(vue(c, etat, f"{lot.stem}:{rang}", morceau.strip()))
    return rangement


def donnees(c, doutes=False):
    etat, points = lire_etat(c), a_lever(c)
    rangement, diapos = blocs_par_diapo(c, etat), []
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
                "blocs": blocs,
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
