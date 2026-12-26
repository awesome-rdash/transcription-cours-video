"""La page de garde : de quel cours il s'agit, son plan, et comment le texte a été fait."""

import re
from pathlib import Path

from cours.duree import duree_du_cours
from cours.intitules import periode, seance, unite
from cours.personnes import etiquette, intervenants, noms
from cours.relecture import etendue
from pdf.balises import reunir, texte
from pdf.images import integrer
from socle.temps import date_fr, duree_fr


def garde(cours, texte_redige):
    """Une information absente ne laisse ni ligne ni étiquette vide."""
    infos, duree = cours.infos, duree_du_cours(cours)
    orateurs = intervenants(infos)
    faits = {
        etiquette("Intervenant", "Intervenants", orateurs): noms(orateurs),
        "Période": periode(infos),
        "Mise en ligne": date_fr(infos.get("date_video")),
        "Durée": duree_fr(duree) if duree else "",
    }
    diplome = reunir(" · ", texte(infos.get("diplome")), texte(infos.get("annee_etude")))
    return f"""<div class="garde">
<div class="haut">
<div class="etablissement"><div><b>{texte(infos.get("organisme"))}</b>{diplome}</div>{logo(infos)}</div>
<div>{etiquettes(infos)}</div>
<h1>{texte(infos["titre"])}</h1>
<div class="faits">{"".join(f"<div><span>{k}</span><b>{texte(v)}</b></div>" for k, v in faits.items() if v)}</div>
</div>
{plan(texte_redige)}
<p class="origine">{origine(infos)}</p>
</div>"""


def etiquettes(infos):
    classes = {"seance": seance(infos), "ue": unite(infos)}
    return "".join(f'<span class="{classe}">{texte(v)}</span>' for classe, v in classes.items() if v)


def plan(texte_redige):
    """Les grandes parties du texte rédigé, en liens. Rien si le texte n'en a pas."""
    parties = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', texte_redige)
    liens = "".join(f'<li><a href="#{ancre}">{titre}</a></li>' for ancre, titre in parties)
    return f'<div class="plan"><h2>Dans ce cours</h2><ol>{liens}</ol></div>' if liens else ""


def origine(infos):
    """Sans elle, le nom de l'organisme ferait passer le document pour officiel."""
    r = infos.get("relecture_humaine")
    relu = "sans relecture humaine"
    if r:
        relu = f"relu{' en partie' if etendue(r) else ''} par {texte(r.get('par')) or 'une personne'}"
    return (
        f"Texte rédigé par une IA d'après l'enregistrement du cours, {relu}. "
        "Document non officiel, non relu par l'intervenant."
    )


def logo(infos):
    chemin = Path(infos["logo"]).expanduser() if infos.get("logo") else None
    return f'<img src="{integrer(chemin)}" alt="">' if chemin and chemin.is_file() else ""
