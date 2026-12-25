"""L'état du cours, provisoire ou définitif : calculé d'après ce qui reste à faire, jamais choisi."""

from datetime import datetime

from cours.corrections import a_lever
from cours.verrous import ecoute_en_attente
from pivot_du_cours.refuser_document_incomplet import RETOURS_EN_ATTENTE


def raisons_du_provisoire(c, ouverts):
    raisons = []
    if ouverts:
        raisons.append(f"{ouverts} point{'s' if ouverts > 1 else ''} à trancher")
    if ecoute_en_attente(c.travail):
        raisons.append(RETOURS_EN_ATTENTE)
    # Une écoute que personne n'a prévue ne manque pas : le document dit déjà « Pas de relecture humaine ».
    if c.infos.get("ecoute_humaine"):
        r = c.infos.get("relecture_humaine")
        if not r:
            raisons.append("écoute humaine prévue, pas faite")
        elif r["ecoutees"] < r["total"]:
            unite = r["unite"] + ("s" if r["ecoutees"] > 1 else "")
            raisons.append(f"écoute humaine partielle, {r['ecoutees']} {unite} sur {r['total']}")
    return raisons


def calculer_etat(c):
    ouverts = len(a_lever(c))
    raisons = raisons_du_provisoire(c, ouverts)
    return {
        "version": "provisoire" if raisons else "definitif",
        "raisons": raisons,
        "assemble_le": datetime.now().astimezone().isoformat(timespec="minutes"),
        "relecture_ia": c.infos["relecture_modele"],
        "relecture_humaine": c.infos.get("relecture_humaine"),
        "points_ouverts": ouverts,
    }
