"""Les bilans de la notice : ce qui s'est passé pour ce document, étape par étape."""

from datetime import datetime

from mise_en_forme.markdown_en_html import icone
from mise_en_forme.mention_relecture_humaine import relecture_humaine
from phase3.diapos_exportees.choisir_diapos_exportees import diapos_exportees
from phase3.pdf.briques_html import compter, insecable, texte
from socle.horodatages_affiches import date_fr, hms


def bilans(pivot, credits):
    """Ce qui s'est passé pour ce document, une phrase par étape d'ETAPES."""
    infos, verification = {**pivot["cours"], **pivot["redaction"]}, pivot["verification"]
    points, citees = verification["doutes"] + verification["ecarts"], len(verification["sources"])
    duree = f" de {hms(infos['duree'])}" if infos.get("duree") else ""
    acces = f", récupéré le {date_fr(infos['date_acces'][:10])}" if infos.get("date_acces") else ""
    modele, relecture = insecable(infos.get("redaction_modele")), infos.get("relecture_modele")
    sources_citees = f" {compter(citees, 'source')} citée{'s' if citees > 1 else ''}, voir la fiche technique."
    return [
        f"Enregistrement{duree}{acces}.",
        bilan_diapos(pivot["diapos"]),
        bilan_transcription(pivot["transcription"]),
        f"{compter(infos['lots'], 'lot')}, {compter(verification['corrections'], 'correction')}."
        + (f" Modèle : {modele}." if modele else ""),
        (f"Relecture complète par {insecable(relecture)}." if relecture != "aucune" else "Pas de relecture complète.")
        + (sources_citees if citees else ""),
        bilan_doutes(
            points, verification["doutes_maintenus"], pivot["etat"]["points_ouverts"], texte(infos.get("realise_par"))
        )
        + f" {texte(relecture_humaine(infos))}.",
        f"PDF créé le {date_fr(datetime.now().date().isoformat())}, outil version {texte(credits['version'])}.",
    ]


def bilan_diapos(toutes):
    diapos = diapos_exportees(toutes)
    images = [d for d in diapos if d.get("image")]
    if not images:
        return "Pas d'image de diapo dans ce document."
    pages = sum((d.get("support") or {}).get("pris") == "page" for d in images)
    origines = [
        f"{compter(pages, 'page')} du support" if pages else "",
        f"{compter(len(images) - pages, 'capture')} de la vidéo" if len(images) > pages else "",
    ]
    # Sans cette phrase, un numéro de diapo qui manque passerait pour un oubli.
    muettes = len(toutes) - len(diapos)
    retirees = (
        f" {compter(muettes, 'diapo')} sans rien à en dire, pas reprise{'s' if muettes > 1 else ''}." if muettes else ""
    )
    return f"{compter(len(images), 'diapo')} : {' et '.join(o for o in origines if o)}.{retirees}"


def bilan_transcription(transcription):
    """Sans logiciel : le cours est parti de sous-titres existants."""
    mots = f"{compter(transcription['mots'], 'mot')}. " if transcription.get("mots") else ""
    modele = insecable(transcription.get("modele"))
    if not transcription.get("logiciel"):
        return f"{mots}Origine : {modele}." if modele else mots
    calcul = f"{transcription['calcul_s'] / 60:.0f} min de calcul. " if transcription.get("calcul_s") else ""
    return f"{mots}{calcul}Logiciel : {texte(transcription['logiciel'])}, modèle {modele}."


def bilan_doutes(points, gardes, ouverts, juge):
    if not points:
        return "Aucun point à trancher."
    par = f" par {juge}" if juge else ""
    if gardes == points:
        return f"{compter(points, 'point')}, présentés et gardés en doute {icone('doute')}."
    tranches = points - gardes - ouverts
    etats = [
        f"{compter(tranches, 'point')} tranché{'s' if tranches > 1 else ''}{par}" if tranches else "",
        f"{compter(gardes, 'doute')} maintenu{'s' if gardes > 1 else ''} {icone('doute')}" if gardes else "",
        f"{compter(ouverts, 'point')} encore à trancher" if ouverts else "",
    ]
    return f"{', '.join(e for e in etats if e)}."
