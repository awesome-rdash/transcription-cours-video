"""Les bilans de la notice : ce qui s'est passé pour ce document, étape par étape."""

from datetime import datetime

from cours.corrections import maintenus
from cours.duree import duree_du_cours
from cours.relecture import relecture_humaine
from pdf.balises import compter, insecable, texte
from pdf.contenu import icone
from socle.temps import date_fr, duree_fr


def bilans(cours, credits):
    """Ce qui s'est passé pour ce document, une phrase par étape d'ETAPES."""
    infos, corrections = cours.infos, cours.corrections()
    corriges = sum(c["type"] == "correction" for c in corrections)
    citees = len({s["titre"] for c in corrections for s in c.get("sources") or []})
    duree = duree_du_cours(cours)
    acces = f", récupéré le {date_fr(infos['date_acces'][:10])}" if infos.get("date_acces") else ""
    modele, relecture = insecable(infos.get("redaction_modele")), infos.get("relecture_modele")
    sources_citees = f" {compter(citees, 'source')} citée{'s' if citees > 1 else ''}, voir la fiche technique."
    return [
        f"{f'Cours de {duree_fr(duree)}' if duree else 'Enregistrement'}{acces}.",
        bilan_diapos(cours.diapos),
        bilan_transcription(cours.transcription),
        f"{compter(len(cours.lots), 'lot')}, {compter(corriges, 'correction')}."
        + (f" Modèle : {modele}." if modele else ""),
        (f"Relecture complète par {insecable(relecture)}." if relecture != "aucune" else "Pas de relecture complète.")
        + (sources_citees if citees else ""),
        bilan_doutes(len(corrections) - corriges, len(maintenus(corrections)), texte(infos.get("realise_par")))
        + f" {texte(relecture_humaine(infos))}.",
        f"PDF créé le {date_fr(datetime.now().date().isoformat())}, outil version {texte(credits['version'])}.",
    ]


def bilan_diapos(diapos):
    images = [d for d in diapos if d.get("image")]
    if not images:
        return "Pas d'image de diapo dans ce document."
    pages = sum((d.get("support") or {}).get("pris") == "page" for d in images)
    origines = [
        f"{compter(pages, 'page')} du support" if pages else "",
        f"{compter(len(images) - pages, 'capture')} de la vidéo" if len(images) > pages else "",
    ]
    return f"{compter(len(images), 'diapo')} : {' et '.join(o for o in origines if o)}."


def bilan_transcription(transcription):
    """Sans logiciel : le cours est parti de sous-titres existants."""
    mots = f"{compter(transcription['mots'], 'mot')}. " if transcription.get("mots") else ""
    modele = insecable(transcription.get("modele"))
    if not transcription.get("logiciel"):
        return f"{mots}Origine : {modele}." if modele else mots
    calcul = f"{transcription['calcul_s'] / 60:.0f} min de calcul. " if transcription.get("calcul_s") else ""
    return f"{mots}{calcul}Logiciel : {texte(transcription['logiciel'])}, modèle {modele}."


def bilan_doutes(points, gardes, juge):
    if not points:
        return "Aucun point à trancher."
    par = f" par {juge}" if juge else ""
    if gardes == points:
        return f"{compter(points, 'point')}, présentés et gardés en doute {icone('doute')}."
    reste = f", {compter(gardes, 'doute')} maintenu{'s' if gardes > 1 else ''} {icone('doute')}" if gardes else ""
    return f"{compter(points - gardes, 'point')} tranché{'s' if points - gardes > 1 else ''}{par}{reste}."
