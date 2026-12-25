"""L'état du cours, provisoire ou définitif : calculé d'après ce qui reste à faire, jamais choisi."""

from datetime import datetime

from dossier_du_cours.niveau_de_relecture import niveau_du_cours
from dossier_du_cours.retours_en_attente import ecoute_en_attente
from texte_de_travail.corrections_jsonl import a_lever


def raisons_du_provisoire(c, ouverts):
    raisons = []
    if ouverts:
        raisons.append(f"{ouverts} point{'s' if ouverts > 1 else ''} à trancher")
    if ecoute_en_attente(c.dossier):
        raisons.append("retours de la page d'écoute pas reportés")
    if c.infos.get("reecoute_a_faire"):
        raisons.append("passages douteux pas encore réécoutés")
    # Une écoute que personne n'a prévue ne manque pas : le document dit déjà « Pas de relecture humaine ».
    if niveau_du_cours(c.infos) >= 2:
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
        "niveau": niveau_du_cours(c.infos),
    }
