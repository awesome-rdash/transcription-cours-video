"""Où un cours se range : son périmètre et sa place dedans, d'après la règle d'« emplacements » des réglages."""

import re

from socle.chemins_du_skill import MAISON
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import lire_json

SANS_REGLE = [{"dossier": "{type} {numero} {titre}"}]
CHAMP = re.compile(r"\{(\w+)\}")


def regles_avec_perimetre():
    return [r for r in lire_json(MAISON / "reglages.json", {}).get("emplacements") or [] if r.get("perimetre")]


def regle_du_perimetre(perimetre):
    """Un cours sans périmètre prend la seule règle qui existe : entre plusieurs, on ne devine pas."""
    regles = [r for r in regles_avec_perimetre() if perimetre in (None, r["perimetre"])]
    return regles[0] if perimetre and regles or len(regles) == 1 else {}


def perimetre_a_noter(donne):
    """Pour la fiche d'un cours : celui que la personne a donné, sinon celui de la seule règle, sinon None."""
    connus = sorted({r["perimetre"] for r in regles_avec_perimetre()})
    if not donne and len(connus) > 1:
        erreur(f"périmètre à demander à la personne : {', '.join(connus)}, ou un autre.")
    return donne or next(iter(connus), None)


def remplir(modele, infos):
    """Une information inconnue disparaît du modèle ; si toutes manquent, il ne reste rien."""
    connus = {c: " ".join(str(infos[c]).split()) for c in CHAMP.findall(modele) if infos.get(c)}
    if not connus:
        return ""
    return " ".join(CHAMP.sub(lambda m: connus.get(m[1], ""), modele).split())


def place_du_cours(infos):
    """{"perimetre", "arborescence": [{"dossier", "fichier"}]} : ce qu'un élément donne au nom du dossier, et à celui
    des fichiers. Sans « fichier » dans la règle, c'est le même."""
    regle = regle_du_perimetre(infos.get("perimetre"))
    for modeles in (regle.get("arborescence") or SANS_REGLE, SANS_REGLE):
        formes = ((m["dossier"], m.get("fichier") or m["dossier"]) for m in modeles)
        elements = [{"dossier": remplir(d, infos), "fichier": remplir(f, infos)} for d, f in formes]
        if elements := [e for e in elements if e["dossier"] or e["fichier"]]:
            break
    return {"perimetre": infos.get("perimetre") or regle.get("perimetre"), "arborescence": elements}
