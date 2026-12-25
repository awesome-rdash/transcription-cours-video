"""Tous les contrôles des lots rédigés, et leur bilan."""

from cours.parties import compter_mots
from redaction.controles.diapos import controler_diapos
from redaction.controles.doutes import controler_doutes
from redaction.controles.ecarts import controler_comparaisons, controler_ecarts
from redaction.controles.longueurs import controler_longueurs
from redaction.controles.nombres import controler_nombres
from redaction.controles.oral import controler_oral
from socle.fichiers import lire_jsonl
from texte_de_travail.marques_du_texte import MARQUE


def controler(c):
    """Erreurs à corriger, puis points à regarder (un nombre écrit autrement n'est pas une faute)."""
    erreurs, a_voir = [], []
    vues, mots_redige = [], 0
    for lot, redige, corr in zip(c.lots, c.morceaux("redige.md"), c.morceaux("corrections.jsonl")):
        if not redige.exists():
            erreurs.append(f"{redige.name} manque")
            continue
        texte, corrections = redige.read_text(encoding="utf-8-sig"), lire_jsonl(corr)
        mots_redige += len(texte.split())
        vues += [int(n) for n in MARQUE.findall(texte)]
        erreurs += [f"{redige.name} : {x}" for x in controler_doutes(texte, corrections)]
        erreurs += [f"{redige.name} : {x}" for x in controler_ecarts(texte, corrections)]
        a_voir += [f"{redige.name} : {x}" for x in controler_comparaisons(corrections)]
        source = lot.read_text(encoding="utf-8")
        a_voir += [f"{redige.name} : {x}" for x in controler_longueurs(texte)]
        a_voir += [f"{redige.name} : {x}" for x in controler_oral(texte, c.diapos)]
        a_voir += [f"{redige.name} : {x}" for x in controler_nombres(texte, source, corrections, c.diapos)]
    erreurs += controler_diapos(c, vues)
    mots = compter_mots(c.segments)
    if mots and mots_redige / mots < 0.25:
        a_voir.append("texte rédigé très court : moins d'un quart de l'oral, des informations ont pu être perdues")
    print(f"{mots} mots dits, {mots_redige} mots rédigés ({100 * mots_redige / max(mots, 1):.0f} %).")
    for titre, liste in (("À CORRIGER", erreurs), ("À REGARDER", a_voir)):
        print(f"\n{titre} : {len(liste)}")
        print("\n".join(f"- {x}" for x in liste))
    return not erreurs
