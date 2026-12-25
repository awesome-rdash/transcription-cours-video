"""De l'ancien travail/infos.json à fiche.json et exports.json, sans rien perdre en silence."""

import re

# Ce qui change de nom ou de fichier. Toute autre clé passe telle quelle.
REMPLACEES = {"pdf", "livres", "sources_externes", "ecoute_humaine", "intervenant"}


def en_personnes(valeur):
    """« Dr Anne Martin » devient {"nom": "Anne Martin", "statut": "Dr"}."""
    gens = []
    for p in valeur if isinstance(valeur, list) else [valeur]:
        if isinstance(p, str):
            statut, nom = re.fullmatch(r"(?:(Dre?|Pre?)\.? )?(.*)", p.strip(), re.DOTALL).groups()
            p = {"nom": nom, **({"statut": statut} if statut else {})}
        if p and p.get("nom"):
            gens.append(p)
    return gens


def niveau_d_apres(infos, redige):
    """Ce qui a été fait, ou prévu, dit le niveau. Un cours pas rédigé prend celui d'un cours neuf."""
    if "niveau" in infos:
        return infos["niveau"]
    if not redige or infos.get("ecoute_humaine") and infos.get("sources_externes"):
        return 3
    return 2 if infos.get("ecoute_humaine") else 1


def convertir(infos, redige, perimetre):
    """Rend (fiche, exports)."""
    fiche = {k: v for k, v in infos.items() if k not in REMPLACEES}
    if gens := infos.get("intervenants") or infos.get("intervenant"):
        fiche["intervenants"] = en_personnes(gens)
    if infos.get("auteurs_support"):
        fiche["auteurs_support"] = en_personnes(infos["auteurs_support"])
    if perimetre and not fiche.get("perimetre"):
        fiche["perimetre"] = perimetre
    fiche.setdefault("profil", "cours-ifsi")
    fiche["niveau"] = niveau_d_apres(infos, redige)
    exports = {"pdf": "oui" if infos.get("pdf") is True else infos.get("pdf"), "livraisons": infos.get("livres")}
    return fiche, {k: v for k, v in exports.items() if v}
