"""Tous les contrôles des lots rédigés, et leur bilan."""

from cours.parties import compter_mots
from redaction.controles.controler_sources import controler_sources
from redaction.controles.controler_sources_consultees import controler_sources_consultees
from redaction.controles.diapos import controler_diapos
from redaction.controles.doutes import controler_doutes
from redaction.controles.ecarts import controler_comparaisons, controler_ecarts, controler_titres_des_sources
from redaction.controles.longueurs import controler_longueurs
from redaction.controles.nombres import controler_nombres
from redaction.controles.oral import controler_oral
from socle.fichiers import lire_json, lire_jsonl
from texte_de_travail.marques_du_texte import MARQUE
from texte_de_travail.profil_de_regles import profil_du_cours


def relever(c):
    """Erreurs à corriger, puis points à regarder (un nombre écrit autrement n'est pas une faute)."""
    erreurs, a_voir = [], []
    profil = profil_du_cours(c.infos)
    seuils = profil.seuils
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
        erreurs += [f"{redige.name} : {x}" for x in controler_sources(corrections)]
        a_voir += [f"{redige.name} : {x}" for x in controler_comparaisons(corrections)]
        a_voir += [f"{redige.name} : {x}" for x in controler_titres_des_sources(texte, corrections)]
        source = lot.read_text(encoding="utf-8")
        a_voir += [f"{redige.name} : {x}" for x in controler_longueurs(texte, seuils["mots_par_paragraphe"])]
        oraux = controler_oral(texte, c.diapos, profil.dits_par_nature, seuils["oral_sur_la_diapo"])
        a_voir += [f"{redige.name} : {x}" for x in oraux]
        a_voir += [f"{redige.name} : {x}" for x in controler_nombres(texte, source, corrections, c.diapos)]
    erreurs += controler_diapos(c, vues)
    consultees = lire_json(c.travail / "sources-consultees.json", [])
    erreurs += [f"sources-consultees.json : {x}" for x in controler_sources_consultees(consultees)]
    mots = compter_mots(c.segments)
    if mots and mots_redige / mots < (part := seuils["part_minimale_de_l_oral"]):
        a_voir.append(
            f"texte rédigé très court : moins de {100 * part:.0f} % de l'oral, des informations ont pu être perdues"
        )
    volume = f"{mots} mots dits, {mots_redige} mots rédigés ({100 * mots_redige / max(mots, 1):.0f} %)."
    return volume, erreurs, a_voir


def controler(c):
    """Affiche le bilan. Vrai s'il n'y a rien à corriger."""
    volume, erreurs, a_voir = relever(c)
    print(volume)
    for titre, liste in (("À CORRIGER", erreurs), ("À REGARDER", a_voir)):
        print(f"\n{titre} : {len(liste)}")
        print("\n".join(f"- {x}" for x in liste))
    return not erreurs
