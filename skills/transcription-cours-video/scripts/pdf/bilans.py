"""Les bilans de la fiche technique : d'où viennent les diapos, ce que sont devenus les doutes."""

from pdf.balises import compter
from pdf.contenu import icone


def bilan_diapos(diapos):
    images = [d for d in diapos if d.get("image")]
    if not images:
        return "aucune image dans ce document"
    pages = sum((d.get("support") or {}).get("pris") == "page" for d in images)
    origines = [
        f"{compter(pages, 'page')} du support" if pages else "",
        f"{compter(len(images) - pages, 'capture')} de la vidéo" if len(images) > pages else "",
    ]
    return " et ".join(o for o in origines if o)


def bilan_doutes(points, gardes, juge):
    if not points:
        return "aucun"
    if gardes == points:
        return f"{points}, présentés et gardés en doute {icone('doute')}"
    par = f" par {juge}" if juge else ""
    reste = f", {compter(gardes, 'doute')} maintenu{'s' if gardes > 1 else ''} {icone('doute')}" if gardes else ""
    return f"{points - gardes} tranché{'s' if points - gardes > 1 else ''}{par}{reste}"
