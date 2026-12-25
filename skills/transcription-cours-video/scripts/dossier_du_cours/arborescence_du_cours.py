"""Où un cours se range : son périmètre et sa place dedans, d'après la règle d'« emplacements » des réglages."""

import re

from socle.chemins_du_skill import MAISON
from socle.console_du_script import erreur
from socle.fichiers_de_donnees import lire_json
from socle.nom_de_fichier_sur import couper

SANS_REGLE = [{"court": "{type} {numero}", "long": "{type} {numero} {titre}"}]
CHAMP = re.compile(r"\{(\w+)\}")
CHAMP_COURT = 30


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


def remplir(modele, infos, longueur=None):
    """Une information inconnue disparaît du modèle ; si toutes manquent, il ne reste rien."""
    connus = {c: " ".join(str(infos[c]).split()) for c in CHAMP.findall(modele) if infos.get(c)}
    if not connus:
        return ""
    return " ".join(CHAMP.sub(lambda m: couper(connus.get(m[1], ""), longueur), modele).split())


def remplir_element(element, infos):
    """Sans numéro, « CM » seul ne distingue pas deux cours : la forme courte prend alors la longue, abrégée."""
    modele = element.get("long") or element["court"]
    if all(infos.get(c) for c in CHAMP.findall(element["court"])):
        court = remplir(element["court"], infos)
    else:
        court = remplir(modele, infos, CHAMP_COURT)
    return {"court": court, "long": remplir(modele, infos)}


def place_du_cours(infos):
    """{"perimetre", "arborescence": [{"court", "long"}]}, formes des dossiers et des fichiers."""
    regle = regle_du_perimetre(infos.get("perimetre"))
    for modeles in (regle.get("arborescence") or SANS_REGLE, SANS_REGLE):
        if elements := [e for e in (remplir_element(m, infos) for m in modeles) if e["long"]]:
            break
    return {"perimetre": infos.get("perimetre") or regle.get("perimetre"), "arborescence": elements}
