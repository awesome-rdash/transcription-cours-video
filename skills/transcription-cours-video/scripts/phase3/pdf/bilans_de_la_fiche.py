"""Les bilans de la fiche technique : d'où viennent les diapos, ce que sont devenus les doutes et les écarts."""

from mise_en_forme.markdown_en_html import icone
from phase3.diapos_exportees.choisir_diapos_exportees import diapos_exportees
from phase3.pdf.briques_html import compter


def bilan_diapos(toutes):
    diapos = diapos_exportees(toutes)
    images = [d for d in diapos if d.get("image")]
    if not images:
        return "aucune image dans ce document"
    pages = sum((d.get("support") or {}).get("pris") == "page" for d in images)
    origines = [
        f"{compter(pages, 'page')} du support" if pages else "",
        f"{compter(len(images) - pages, 'capture')} de la vidéo" if len(images) > pages else "",
    ]
    # Sans cette phrase, un numéro de diapo qui manque passerait pour un oubli.
    muettes = len(toutes) - len(diapos)
    retirees = (
        f" ; {compter(muettes, 'diapo')} sans rien à en dire, pas reprise{'s' if muettes > 1 else ''}"
        if muettes
        else ""
    )
    return " et ".join(o for o in origines if o) + retirees


def bilan_doutes(points, gardes, ouverts, juge):
    if not points:
        return "aucun"
    if gardes == points:
        return f"{points}, présentés et gardés en doute {icone('doute')}"
    par = f" par {juge}" if juge else ""
    tranches = points - gardes - ouverts
    etats = [
        f"{tranches} tranché{'s' if tranches > 1 else ''}{par}" if tranches else "",
        f"{compter(gardes, 'doute')} maintenu{'s' if gardes > 1 else ''} {icone('doute')}" if gardes else "",
        f"{ouverts} encore à trancher" if ouverts else "",
    ]
    return ", ".join(e for e in etats if e)
